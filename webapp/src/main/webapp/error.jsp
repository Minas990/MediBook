<%@ page contentType="text/html;charset=UTF-8" pageEncoding="UTF-8" isErrorPage="true" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<%@ taglib prefix="fmt" uri="jakarta.tags.fmt" %>
<%--
  Friendly error page used by every servlet (via com.medibook.servlet.Errors) and
  mapped in WEB-INF/web.xml for container errors (404/405/500/Throwable).
  Service failures show the service's error.message; nothing technical or stack-trace
  related is ever rendered.
--%>
<c:set var="containerStatus" value="${requestScope['jakarta.servlet.error.status_code']}"/>
<c:set var="status" value="${not empty errorStatus ? errorStatus : containerStatus}"/>

<c:choose>
  <c:when test="${not empty errorMessage}">
    <c:set var="friendlyMessage" value="${errorMessage}"/>
  </c:when>
  <c:when test="${status == 404}">
    <c:set var="friendlyMessage" value="The page you were looking for could not be found."/>
  </c:when>
  <c:when test="${status == 405}">
    <c:set var="friendlyMessage" value="That action is not available from this page."/>
  </c:when>
  <c:otherwise>
    <c:set var="friendlyMessage" value="An unexpected problem occurred. Please try again."/>
  </c:otherwise>
</c:choose>

<c:set var="target" value="${not empty backUrl ? backUrl : (not empty sessionScope.patientId ? '/doctors' : '/login.jsp')}"/>
<c:set var="pageTitle" value="Something went wrong"/>
<%@ include file="/WEB-INF/jspf/header.jspf" %>

<section class="auth">
  <h1>Something went wrong</h1>
  <p class="notice error"><c:out value="${friendlyMessage}"/></p>
  <c:if test="${not empty errorCode}">
    <p class="muted small">Error code: <code><c:out value="${errorCode}"/></code></p>
  </c:if>
  <div class="actions">
    <a class="btn" href="${ctx}${target}">Go back</a>
  </div>
</section>

<%@ include file="/WEB-INF/jspf/footer.jspf" %>
