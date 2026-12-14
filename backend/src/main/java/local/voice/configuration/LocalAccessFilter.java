package local.voice.configuration;

import jakarta.servlet.FilterChain;
import jakarta.servlet.ServletException;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import java.io.IOException;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Component;
import org.springframework.web.filter.OncePerRequestFilter;

/** Local development boundary; this is not multi-user authentication. */
@Component
@RequiredArgsConstructor
public class LocalAccessFilter extends OncePerRequestFilter {
    private final LocalCredential credential;

    @Override
    protected void doFilterInternal(final HttpServletRequest request, final HttpServletResponse response,
                                    final FilterChain chain) throws ServletException, IOException {
        response.setHeader("Cache-Control", "no-store");
        response.setHeader("X-Content-Type-Options", "nosniff");
        final String host = request.getHeader("Host");
        final String origin = request.getHeader("Origin");
        if (!"127.0.0.1:8081".equals(host) || !trustedOrigin(origin)) {
            response.sendError(403);
            return;
        }
        final String path = request.getRequestURI();
        final boolean bootstrap = LocalCredential.BOOTSTRAP_PATH.equals(path) && "GET".equals(request.getMethod());
        if (path.startsWith("/api/") && !bootstrap && !credential.matches(request.getHeader("X-Local-Token"))) {
            response.sendError(403);
            return;
        }
        chain.doFilter(request, response);
    }

    private boolean trustedOrigin(final String origin) {
        return origin == null || "http://127.0.0.1:5173".equals(origin) || "http://127.0.0.1:8081".equals(origin);
    }
}
