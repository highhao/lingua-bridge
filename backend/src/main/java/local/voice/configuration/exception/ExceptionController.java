package local.voice.configuration.exception;

import local.voice.base.dto.ResponseDto;
import local.voice.base.exception.BusinessException;
import local.voice.enums.ErrorCodeEnum;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.http.converter.HttpMessageNotReadableException;
import org.springframework.web.bind.MethodArgumentNotValidException;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.RestControllerAdvice;
import org.springframework.web.method.annotation.MethodArgumentTypeMismatchException;
import org.springframework.web.multipart.MaxUploadSizeExceededException;
import org.springframework.web.multipart.support.MissingServletRequestPartException;

/**
 * Returns stable, non-sensitive error messages to API callers.
 */
@RestControllerAdvice
public class ExceptionController {
    @ExceptionHandler(BusinessException.class)
    ResponseEntity<ResponseDto<Void>> business(final BusinessException exception) {
        final var code = exception.errorCode();
        final String message = switch (code) {
            case CONFLICT -> "A local session already exists; close it or restart the local backend.";
            case SPEECH_BUSY -> "Another translation is processing; wait before retrying.";
            default -> "Unable to process session request";
        };
        return ResponseEntity.status(code.status()).body(ResponseDto.failure(code.code(), message));
    }

    @ExceptionHandler({MethodArgumentNotValidException.class, HttpMessageNotReadableException.class,
            MethodArgumentTypeMismatchException.class, MissingServletRequestPartException.class})
    ResponseEntity<ResponseDto<Void>> invalid() {
        final var code = ErrorCodeEnum.INVALID_REQUEST;
        return ResponseEntity.status(code.status()).body(ResponseDto.failure(code.code(), "Invalid request"));
    }

    @ExceptionHandler(MaxUploadSizeExceededException.class)
    ResponseEntity<ResponseDto<Void>> tooLarge() {
        return ResponseEntity.status(HttpStatus.PAYLOAD_TOO_LARGE)
                .body(ResponseDto.failure(ErrorCodeEnum.INVALID_REQUEST.code(), "Audio exceeds size limit"));
    }
}
