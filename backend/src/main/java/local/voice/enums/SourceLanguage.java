package local.voice.enums;

import lombok.Getter;
import lombok.RequiredArgsConstructor;

@Getter
@RequiredArgsConstructor
public enum SourceLanguage {
    ZH_TW("zh-TW", "繁體中文"), EN("en", "英文");

    private final String code;
    private final String displayName;
}
