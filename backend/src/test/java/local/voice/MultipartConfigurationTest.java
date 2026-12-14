package local.voice;

import jakarta.servlet.MultipartConfigElement;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

@SpringBootTest
class MultipartConfigurationTest {
    @Autowired private MultipartConfigElement multipart;

    @Test
    void acceptedFilesStayBelowTheMemoryThreshold() {
        assertEquals(512 * 1024, multipart.getFileSizeThreshold());
        assertTrue(multipart.getMaxFileSize() < multipart.getFileSizeThreshold());
        assertTrue(multipart.getMaxRequestSize() < multipart.getFileSizeThreshold());
    }
}
