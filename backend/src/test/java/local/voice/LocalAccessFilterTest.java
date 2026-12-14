package local.voice;
import local.voice.configuration.LocalAccessFilter;
import local.voice.configuration.LocalCredential;
import org.junit.jupiter.api.Test;
import org.springframework.mock.web.MockFilterChain;
import org.springframework.mock.web.MockHttpServletRequest;
import org.springframework.mock.web.MockHttpServletResponse;
import static org.junit.jupiter.api.Assertions.*;

class LocalAccessFilterTest {
    @Test void rejectsUntrustedOriginEvenWithBootstrap() throws Exception {
        var request = new MockHttpServletRequest("GET", "/api/v1/bootstrap");
        request.addHeader("Host", "127.0.0.1:8081");
        request.addHeader("Origin", "https://attacker.example");
        var response = new MockHttpServletResponse();
        new LocalAccessFilter(new LocalCredential()).doFilter(request, response, new MockFilterChain());
        assertEquals(403, response.getStatus());
    }
    @Test void rejectsRequestsWithoutToken() throws Exception {
        var request = new MockHttpServletRequest("GET", "/api/v1/languages/gemini-directions");
        request.addHeader("Host", "127.0.0.1:8081");
        var response = new MockHttpServletResponse();
        new LocalAccessFilter(new LocalCredential()).doFilter(request, response, new MockFilterChain());
        assertEquals(403, response.getStatus());
    }
    @Test void rejectsUntrustedHost() throws Exception {
        var request = new MockHttpServletRequest("GET", "/api/v1/bootstrap");
        request.addHeader("Host", "attacker.example:8081");
        var response = new MockHttpServletResponse();
        new LocalAccessFilter(new LocalCredential()).doFilter(request, response, new MockFilterChain());
        assertEquals(403, response.getStatus());
    }
}
