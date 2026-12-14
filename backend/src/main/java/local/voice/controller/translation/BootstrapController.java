package local.voice.controller.translation;

import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.media.Content;
import io.swagger.v3.oas.annotations.responses.ApiResponse;
import io.swagger.v3.oas.annotations.tags.Tag;
import java.util.Map;
import local.voice.configuration.LocalCredential;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequiredArgsConstructor
@Tag(name = "Local access", description = "單機體驗入口")
public class BootstrapController {
    private final LocalCredential credential;

    @GetMapping(LocalCredential.BOOTSTRAP_PATH)
    @Operation(summary = "取得本機憑證", description = "將 token 值填入 Authorize 的 localToken。請勿截圖、分享或填入 Gemini 金鑰。")
    @ApiResponse(responseCode = "200", description = "本機憑證，Java 重啟後失效", useReturnTypeSchema = true)
    @ApiResponse(responseCode = "403", description = "主機或來源不符", content = @Content)
    public Map<String, String> bootstrap() {
        return Map.of("token", credential.value());
    }
}
