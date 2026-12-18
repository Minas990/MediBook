<%@ page contentType="text/html;charset=UTF-8" pageEncoding="UTF-8" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<%@ taglib prefix="fmt" uri="jakarta.tags.fmt" %>
<%-- This page needs data from MyAppointmentsServlet. If opened directly, go through the servlet. --%>
<c:if test="${empty loaded}">
  <c:redirect url="/my-appointments"/>
</c:if>
<c:set var="pageTitle" value="My appointments"/>
<%@ include file="/WEB-INF/jspf/header.jspf" %>

<section class="dashboard-heading">
  <div>
    <h1>My appointments</h1>
    <p class="muted">
      Completed visits: <strong><c:out value="${patient.completedVisits}"/></strong>
      <c:if test="${not empty patient.insurancePlanCode}">
        &middot; Insurance plan: <strong><c:out value="${patient.insurancePlanCode}"/></strong>
      </c:if>
    </p>
  </div>
  <a class="btn" href="${ctx}/doctors">Book new appointment</a>
</section>

<c:if test="${not empty cancelledId}">
  <p class="notice ok">Appointment #<c:out value="${cancelledId}"/> has been cancelled and the time slot was released.</p>
</c:if>

<c:if test="${not empty rescheduledId}">
  <p class="notice ok">Appointment #<c:out value="${rescheduledId}"/> has been rescheduled to the new time slot.</p>
</c:if>

<c:choose>
  <c:when test="${empty appointments}">
    <p class="empty">You have no appointments yet. <a href="${ctx}/doctors">Browse doctors</a> to book one.</p>
  </c:when>
  <c:otherwise>
    <div class="card">
      <div class="table-scroll">
        <table class="appointment-table">
          <thead>
            <tr>
              <th scope="col">#</th>
              <th scope="col">Doctor</th>
              <th scope="col">Date &amp; Time</th>
              <th scope="col">Reason</th>
              <th scope="col">Status</th>
              <th scope="col">Actions</th>
            </tr>
          </thead>
          <tbody>
            <c:forEach var="a" items="${appointments}">
              <tr>
                <td>#<c:out value="${a.appointmentId}"/></td>
                <td>
                  <strong><c:out value="${a.doctorName}"/></strong>
                  <div class="muted small">Room <c:out value="${a.doctorRoom}"/></div>
                </td>
                <td>
                  <strong><c:out value="${a.slotDate}"/></strong>
                  <div class="muted small"><c:out value="${a.startTime}"/></div>
                </td>
                <td><c:out value="${a.reason}"/></td>
                <td>
                  <span class="status-badge status-${a.status}"><c:out value="${a.status}"/></span>
                </td>
                <td>
                  <c:choose>
                    <c:when test="${a.status == 'CONFIRMED'}">
                      <div class="row-actions">
                        <form method="post" action="${ctx}/cancel" class="inline">
                          <input type="hidden" name="appointmentId" value="${a.appointmentId}">
                          <button type="submit" class="btn small danger">Cancel</button>
                        </form>
                        <c:if test="${not empty a.availableSlots}">
                          <form method="post" action="${ctx}/reschedule" class="reschedule-form">
                            <input type="hidden" name="appointmentId" value="${a.appointmentId}">
                            <select name="newSlotId" aria-label="New slot for appointment ${a.appointmentId}" required>
                              <c:forEach var="s" items="${a.availableSlots}">
                                <option value="${s.slotId}">
                                  <c:out value="${s.slotDate}"/> <c:out value="${s.startTime}"/>
                                </option>
                              </c:forEach>
                            </select>
                            <button type="submit" class="btn small">Reschedule</button>
                          </form>
                        </c:if>
                      </div>
                    </c:when>
                    <c:otherwise>
                      <span class="muted small">&mdash;</span>
                    </c:otherwise>
                  </c:choose>
                </td>
              </tr>
            </c:forEach>
          </tbody>
        </table>
      </div>
    </div>
  </c:otherwise>
</c:choose>

<%@ include file="/WEB-INF/jspf/footer.jspf" %>
