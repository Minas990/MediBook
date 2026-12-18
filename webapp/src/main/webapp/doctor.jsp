<%@ page contentType="text/html;charset=UTF-8" pageEncoding="UTF-8" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<%@ taglib prefix="fmt" uri="jakarta.tags.fmt" %>
<%-- This page needs data from DoctorDashboardServlet. If opened directly, go through the servlet. --%>
<c:if test="${empty loaded}">
  <c:redirect url="/doctor"/>
</c:if>
<c:set var="pageTitle" value="Doctor dashboard"/>
<%@ include file="/WEB-INF/jspf/header.jspf" %>

<section class="dashboard-heading">
  <div>
    <p class="eyebrow">CLINIC WORKSPACE</p>
    <h1>Doctor dashboard</h1>
    <p class="muted">Pick a doctor and date to view appointments and mark visits completed.</p>
  </div>
  <c:if test="${not empty selectedDoctor}">
    <span class="schedule-date">
      <c:out value="${selectedDoctor.name}"/> &middot; Room <c:out value="${selectedDoctor.room}"/>
    </span>
  </c:if>
</section>

<c:if test="${not empty completedId}">
  <p class="notice ok">Appointment #<c:out value="${completedId}"/> marked as COMPLETED and patient visit count updated.</p>
</c:if>

<form method="get" action="${ctx}/doctor" class="filter">
  <label for="doctorId">Doctor</label>
  <select id="doctorId" name="doctorId" required>
    <c:forEach var="d" items="${doctors}">
      <option value="${d.doctorId}" ${d.doctorId == selectedDoctorId ? 'selected' : ''}>
        <c:out value="${d.name}"/> (<c:out value="${d.specialty}"/>)
      </option>
    </c:forEach>
  </select>

  <label for="date">Date</label>
  <input id="date" name="date" type="date" value="<c:out value='${selectedDate}'/>" required>

  <button type="submit" class="btn small">Show schedule</button>
</form>

<section class="dashboard-stats" aria-label="Appointment summary">
  <article class="stat-card">
    <span class="stat-label">Day's appointments</span>
    <strong class="stat-value"><c:out value="${totalCount}"/></strong>
    <span class="stat-caption">Total scheduled for <c:out value="${selectedDate}"/></span>
  </article>
  <article class="stat-card">
    <span class="stat-label">Confirmed</span>
    <strong class="stat-value"><c:out value="${confirmedCount}"/></strong>
    <span class="stat-caption">Waiting to be completed</span>
  </article>
  <article class="stat-card">
    <span class="stat-label">Completed visits</span>
    <strong class="stat-value"><c:out value="${completedCount}"/></strong>
    <span class="stat-caption">Finished on <c:out value="${selectedDate}"/></span>
  </article>
</section>

<section class="card dashboard-appointments">
  <div class="dashboard-section-heading">
    <div>
      <h2>Appointment schedule</h2>
      <p class="muted">
        <c:choose>
          <c:when test="${not empty selectedDoctor}">
            <c:out value="${selectedDoctor.name}"/> &mdash; <c:out value="${selectedDate}"/>
          </c:when>
          <c:otherwise>Select a doctor and date above.</c:otherwise>
        </c:choose>
      </p>
    </div>
    <span class="schedule-date"><c:out value="${selectedDate}"/></span>
  </div>

  <div class="table-scroll">
    <table class="appointment-table">
      <thead>
        <tr>
          <th scope="col">Time</th>
          <th scope="col">Patient</th>
          <th scope="col">Phone</th>
          <th scope="col">Reason</th>
          <th scope="col">Status</th>
          <th scope="col">Action</th>
        </tr>
      </thead>
      <tbody>
        <c:choose>
          <c:when test="${empty appointments}">
            <tr>
              <td colspan="6" class="table-empty">
                <strong>No appointments on <c:out value="${selectedDate}"/></strong>
                <span>Choose another doctor or date to view their schedule.</span>
              </td>
            </tr>
          </c:when>
          <c:otherwise>
            <c:forEach var="a" items="${appointments}">
              <tr>
                <td><strong><c:out value="${a.startTime}"/></strong></td>
                <td><c:out value="${a.patientName}"/></td>
                <td class="muted"><c:out value="${a.patientPhone}"/></td>
                <td><c:out value="${a.reason}"/></td>
                <td>
                  <span class="status-badge status-${a.status}"><c:out value="${a.status}"/></span>
                </td>
                <td>
                  <c:choose>
                    <c:when test="${a.status == 'CONFIRMED'}">
                      <form method="post" action="${ctx}/doctor" class="inline">
                        <input type="hidden" name="appointmentId" value="${a.appointmentId}">
                        <input type="hidden" name="doctorId" value="${selectedDoctorId}">
                        <input type="hidden" name="date" value="<c:out value='${selectedDate}'/>">
                        <button type="submit" class="btn small">Mark completed</button>
                      </form>
                    </c:when>
                    <c:otherwise>
                      <span class="muted small">&mdash;</span>
                    </c:otherwise>
                  </c:choose>
                </td>
              </tr>
            </c:forEach>
          </c:otherwise>
        </c:choose>
      </tbody>
    </table>
  </div>
</section>

<div class="actions dashboard-actions">
  <a class="btn" href="${ctx}/doctors">Browse doctors</a>
</div>

<%@ include file="/WEB-INF/jspf/footer.jspf" %>
