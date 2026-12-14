package local.voice.enums;

import lombok.Getter;
import lombok.RequiredArgsConstructor;

/**
 * 僅列出本原型已配置的方向，並不代表供應商服務可用或品質已驗證。
 */
@Getter
@RequiredArgsConstructor
public enum GeminiDirection {
    OUTBOUND("麥克風中文 → 英文譯音", TargetLanguage.EN),
    INBOUND("分頁英文 → 中文譯音", TargetLanguage.ZH_TW);

    private final String displayName;
    private final TargetLanguage targetLanguage;
}
