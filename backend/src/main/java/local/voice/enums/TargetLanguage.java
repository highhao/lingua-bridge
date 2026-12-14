package local.voice.enums;

import lombok.Getter;
import lombok.RequiredArgsConstructor;

/** API 識別碼保持穩定；標準語言代碼與顯示名稱集中管理。 */
@Getter
@RequiredArgsConstructor
public enum TargetLanguage {
    EN("en", "英文", SourceLanguage.ZH_TW),
    JA("ja", "日文", SourceLanguage.ZH_TW),
    ZH_TW("zh-TW", "繁體中文", SourceLanguage.EN);

    private final String code;
    private final String displayName;
    private final SourceLanguage source;
}
