package local.voice.base.dto;

public record ResponseDto<T>(boolean success, T data, String code, String error) {
    public static <T> ResponseDto<T> success(T data) {
        return new ResponseDto<>(true, data, null, null);
    }

    public static ResponseDto<Void> failure(String code, String error) {
        return new ResponseDto<>(false, null, code, error);
    }
}
