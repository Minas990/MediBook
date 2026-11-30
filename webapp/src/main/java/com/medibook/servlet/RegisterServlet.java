package com.medibook.servlet;

import com.google.gson.JsonObject;
import com.medibook.client.ApiClient;
import com.medibook.client.ApiResponse;
import com.medibook.client.ServiceUnavailableException;
import com.medibook.config.AppConfig;
import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import java.io.IOException;

/** register.jsp posts here; calls Patient POST /api/patients/register. */
@WebServlet("/register")
public class RegisterServlet extends HttpServlet {

    private static final String BACK = "/register.jsp";

    @Override
    protected void doGet(HttpServletRequest req, HttpServletResponse resp) throws IOException {
        resp.sendRedirect(req.getContextPath() + BACK);
    }

    @Override
    protected void doPost(HttpServletRequest req, HttpServletResponse resp) throws ServletException, IOException {
        req.setCharacterEncoding("UTF-8");

        JsonObject body = new JsonObject();
        body.addProperty("name", nullToEmpty(req.getParameter("name")));
        body.addProperty("email", nullToEmpty(req.getParameter("email")));
        body.addProperty("phone", nullToEmpty(req.getParameter("phone")));
        body.addProperty("password", nullToEmpty(req.getParameter("password")));
        String plan = Errors.trimToNull(req.getParameter("insurancePlanCode"));
        if (plan != null) {
            body.addProperty("insurance_plan_code", plan);
        }

        try {
            ApiResponse reply = ApiClient.post(AppConfig.PATIENT_URL + "/api/patients/register", body);
            if (reply.status() == 201) {
                resp.sendRedirect(req.getContextPath() + "/login.jsp?registered=1");
            } else {
                Errors.fromResponse(req, resp, reply, BACK);
            }
        } catch (ServiceUnavailableException e) {
            Errors.unavailable(req, resp, BACK);
        }
    }

    private static String nullToEmpty(String value) {
        return value == null ? "" : value;
    }
}
