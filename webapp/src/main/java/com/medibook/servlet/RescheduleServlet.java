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
import jakarta.servlet.http.HttpSession;
import java.io.IOException;

/** F2 Reschedule: calls Appointment PUT /api/appointments/{id}/reschedule with new_slot_id. */
@WebServlet("/reschedule")
public class RescheduleServlet extends HttpServlet {

    private static final String BACK = "/my-appointments";

    @Override
    protected void doGet(HttpServletRequest req, HttpServletResponse resp) throws IOException {
        resp.sendRedirect(req.getContextPath() + BACK);
    }

    @Override
    protected void doPost(HttpServletRequest req, HttpServletResponse resp) throws ServletException, IOException {
        req.setCharacterEncoding("UTF-8");

        HttpSession session = req.getSession(false);
        if (session == null || session.getAttribute("patientId") == null) {
            resp.sendRedirect(req.getContextPath() + "/login.jsp");
            return;
        }

        Integer appointmentId = Errors.parsePositiveInt(req.getParameter("appointmentId"));
        Integer newSlotId = Errors.parsePositiveInt(req.getParameter("newSlotId"));
        if (appointmentId == null || newSlotId == null) {
            Errors.show(req, resp, "Please select a valid new time slot", BACK);
            return;
        }

        JsonObject body = new JsonObject();
        body.addProperty("new_slot_id", newSlotId);

        try {
            ApiResponse reply = ApiClient.put(
                    AppConfig.APPOINTMENT_URL + "/api/appointments/" + appointmentId + "/reschedule",
                    body);
            if (!reply.isSuccess()) {
                Errors.fromResponse(req, resp, reply, BACK);
                return;
            }
            resp.sendRedirect(req.getContextPath() + BACK + "?rescheduled=" + appointmentId);
        } catch (ServiceUnavailableException e) {
            Errors.unavailable(req, resp, BACK);
        }
    }
}
