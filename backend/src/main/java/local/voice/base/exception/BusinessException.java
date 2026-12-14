package local.voice.base.exception;

import local.voice.enums.ErrorCodeEnum;

public class BusinessException extends RuntimeException {
    private final ErrorCodeEnum errorCode;

    public BusinessException(ErrorCodeEnum errorCode) {
        this.errorCode = errorCode;
    }

    public ErrorCodeEnum errorCode() {
        return errorCode;
    }
}
