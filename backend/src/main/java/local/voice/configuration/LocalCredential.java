package local.voice.configuration;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.SecureRandom;
import java.util.Base64;
import org.springframework.stereotype.Component;

/** 單一 JVM 生命週期內共用，重啟即失效。 */
@Component
public class LocalCredential {
    public static final String BOOTSTRAP_PATH = "/api/v1/bootstrap";
    private final String token;

    public LocalCredential() {
        final byte[] bytes = new byte[32];
        new SecureRandom().nextBytes(bytes);
        token = Base64.getUrlEncoder().withoutPadding().encodeToString(bytes);
    }

    public String value() {
        return token;
    }

    public boolean matches(final String supplied) {
        return supplied != null && MessageDigest.isEqual(token.getBytes(StandardCharsets.UTF_8),
                supplied.getBytes(StandardCharsets.UTF_8));
    }
}
