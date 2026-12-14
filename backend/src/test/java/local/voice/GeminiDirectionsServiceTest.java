package local.voice;

import local.voice.enums.GeminiDirection;
import local.voice.service.translation.GetGeminiDirectionsService;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class GeminiDirectionsServiceTest {
    @Test void returnsConfiguredDirectionsWithoutClaimingAvailability() {
        final var response = new GetGeminiDirectionsService().request(null);
        assertTrue(response.success());
        assertEquals(2, response.data().size());
        assertTrue(response.data().stream().anyMatch(item -> item.id() == GeminiDirection.OUTBOUND && item.targetCode().equals("en")));
        assertTrue(response.data().stream().anyMatch(item -> item.id() == GeminiDirection.INBOUND && item.targetCode().equals("zh-TW")));
    }
}
