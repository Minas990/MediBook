package com.medibook.filter;

import jakarta.servlet.Filter;
import jakarta.servlet.FilterChain;
import jakarta.servlet.ServletException;
import jakarta.servlet.ServletRequest;
import jakarta.servlet.ServletResponse;
import jakarta.servlet.annotation.WebFilter;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import jakarta.servlet.http.HttpSession;
import java.io.IOException;
import java.util.Set;

/** Every page except login and register needs a logged-in patient in the session. */
@WebFilter("/*")
public class AuthFilter implements Filter {

        private static final Set<String> PUBLIC_PATHS = Set.of(
            "/login.jsp", "/register.jsp", "/login", "/register",
            "/doctor", "/doctor.jsp", "/doctor-dashboard", "/doctor-dashboard.jsp");

    @Override
    public void doFilter(ServletRequest req, ServletResponse res, FilterChain chain)
            throws IOException, ServletException {
        HttpServletRequest request = (HttpServletRequest) req;
        HttpServletResponse response = (HttpServletResponse) res;

        String path = request.getRequestURI().substring(request.getContextPath().length());
        boolean isPublic = PUBLIC_PATHS.contains(path) || path.startsWith("/css/");

        HttpSession session = request.getSession(false);
        boolean loggedIn = session != null && session.getAttribute("patientId") != null;

        if (isPublic || loggedIn) {
            chain.doFilter(req, res);
        } else {
            response.sendRedirect(request.getContextPath() + "/login.jsp");
        }
    }
}
