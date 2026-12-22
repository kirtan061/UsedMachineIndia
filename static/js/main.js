document.addEventListener("DOMContentLoaded", () => {
  // Auto-dismiss transient success/info alerts after 5 seconds.
  const alerts = document.querySelectorAll(".alert-dismissible");
  alerts.forEach((alert) => {
    setTimeout(() => {
      if (window.bootstrap && bootstrap.Alert) {
        const instance = bootstrap.Alert.getOrCreateInstance(alert);
        instance.close();
      }
    }, 5000);
  });
});
