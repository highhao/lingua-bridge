package local.voice.enums;

import lombok.Getter;
import lombok.RequiredArgsConstructor;

/** API 識別碼保持穩定；標準語言代碼與顯示名稱集中管理。 */
@Getter
@RequiredArgsConstructor
public enum TargetLanguage {
    EN("en"),
    ZH_TW("zh-TW");

    private final String code;
}
