package local.voice.configuration;

import jakarta.servlet.FilterChain;
import jakarta.servlet.ServletException;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.SecureRandom;
import java.util.Base64;
import org.springframework.stereotype.Component;
import org.springframework.web.filter.OncePerRequestFilter;

/** Local development boundary; this is not multi-user authentication. */
@Component
public class LocalAccessFilter extends OncePerRequestFilter {
    private final String token;

    public LocalAccessFilter() {
        byte[] bytes = new byte[32];
        new SecureRandom().nextBytes(bytes);
        token = Base64.getUrlEncoder().withoutPadding().encodeToString(bytes);
    }

    @Override
    protected void doFilterInternal(final HttpServletRequest request, final HttpServletResponse response,
                                    final FilterChain chain) throws ServletException, IOException {
        response.setHeader("Cache-Control", "no-store");
        response.setHeader("X-Content-Type-Options", "nosniff");
        String host = request.getHeader("Host");
        String origin = request.getHeader("Origin");
        if (!"127.0.0.1:8081".equals(host) || (origin != null && !"http://127.0.0.1:5173".equals(origin) && !"http://127.0.0.1:8081".equals(origin))) {
            response.sendError(403);
            return;
        }
        if (request.getRequestURI().equals("/api/v1/bootstrap") && request.getMethod().equals("GET")) {
            response.setContentType("application/json");
            response.getWriter().write("{\"token\":\"" + token + "\"}");
            return;
        }
        if (request.getRequestURI().startsWith("/api/")) {
            String supplied = request.getHeader("X-Local-Token");
            if (supplied == null || !MessageDigest.isEqual(token.getBytes(StandardCharsets.UTF_8), supplied.getBytes(StandardCharsets.UTF_8))) {
                response.sendError(403);
                return;
            }
        }
        chain.doFilter(request, response);
    }
}
