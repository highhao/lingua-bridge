package local.voice.enums;

import org.springframework.http.HttpStatus;

public enum ErrorCodeEnum {
    INVALID_REQUEST("SYS_002", HttpStatus.BAD_REQUEST),
    NOT_FOUND("SESSION_001", HttpStatus.NOT_FOUND),
    CONFLICT("SESSION_002", HttpStatus.CONFLICT),
    SPEECH_BUSY("SPEECH_002", HttpStatus.CONFLICT),
    LANGUAGE_UNAVAILABLE("LANG_001", HttpStatus.UNPROCESSABLE_ENTITY),
    SPEECH_FAILED("SPEECH_001", HttpStatus.SERVICE_UNAVAILABLE),
    INTERNAL_ERROR("SYS_001", HttpStatus.INTERNAL_SERVER_ERROR);
    private final String code;
    private final HttpStatus status;

    ErrorCodeEnum(final String code, final HttpStatus status) {
        this.code = code;
        this.status = status;
    }

    public String code() {
        return code;
    }

    public HttpStatus status() {
        return status;
    }
}
