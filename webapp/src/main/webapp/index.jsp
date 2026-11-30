<%@ page contentType="text/html;charset=UTF-8" pageEncoding="UTF-8" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<%@ taglib prefix="fmt" uri="jakarta.tags.fmt" %>
<%-- This page needs data from DoctorServlet. If it was opened directly, go through the servlet. --%>
<c:if test="${empty loaded}">
  <c:redirect url="/doctors"/>
</c:if>
<c:set var="pageTitle" value="Doctors"/>
<%@ include file="/WEB-INF/jspf/header.jspf" %>

<h1>Our doctors</h1>

<form method="get" action="${ctx}/doctors" class="filter">
  <label for="specialty">Specialty</label>
  <select id="specialty" name="specialty">
    <option value="">All specialties</option>
    <c:forEach var="s" items="${specialties}">
      <option value="<c:out value='${s}'/>" ${s == selectedSpecialty ? 'selected' : ''}><c:out value="${s}"/></option>
    </c:forEach>
  </select>
  <button type="submit" class="btn small">Filter</button>
  <c:if test="${not empty selectedSpecialty}">
    <a href="${ctx}/doctors" class="clear">Show all</a>
  </c:if>
</form>

<c:choose>
  <c:when test="${empty doctors}">
    <p class="empty">No doctors found for this specialty. Choose another one or show all doctors.</p>
  </c:when>
  <c:otherwise>
    <ul class="doctor-list">
      <c:forEach var="d" items="${doctors}">
        <li class="doctor">
          <div class="doctor-main">
            <h2><c:out value="${d.name}"/></h2>
            <p class="muted"><c:out value="${d.specialty}"/> &middot; Room <c:out value="${d.room}"/></p>
          </div>
          <div class="doctor-fee">
            <span class="fee"><fmt:formatNumber value="${d.consultationFee}" pattern="#,##0.00"/> EGP</span>
            <span class="muted small">consultation</span>
          </div>
          <a class="btn" href="${ctx}/slots?doctorId=${d.doctorId}">See available slots</a>
        </li>
      </c:forEach>
    </ul>
  </c:otherwise>
</c:choose>

<%@ include file="/WEB-INF/jspf/footer.jspf" %>
