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

  // One-click Copy Share Link button on listing detail page.
  const copyBtn = document.getElementById("copyShareLink");
  if (copyBtn) {
    copyBtn.addEventListener("click", async () => {
      const url = copyBtn.dataset.url || window.location.href;
      try {
        await navigator.clipboard.writeText(url);
        const orig = copyBtn.innerHTML;
        copyBtn.innerHTML = '<i class="bi bi-check2 me-1"></i>Copied!';
        setTimeout(() => { copyBtn.innerHTML = orig; }, 2000);
      } catch (_) {
        window.prompt("Copy this listing link:", url);
      }
    });
  }

  // Print Specification Sheet button.
  const printBtn = document.getElementById("printSpecSheet");
  if (printBtn) {
    printBtn.addEventListener("click", () => window.print());
  }

  // Compare form: combine selected machine dropdown IDs cleanly.
  const compareForm = document.getElementById("compareForm");
  if (compareForm) {
    compareForm.addEventListener("submit", () => {
      const ids = [];
      compareForm.querySelectorAll(".compare-select").forEach((sel) => {
        if (sel.value && !ids.includes(sel.value)) {
          ids.push(sel.value);
        }
      });
      const input = document.getElementById("compareIdsInput");
      if (input) input.value = ids.join(",");
    });
  }

  // Estimated EMI / Financing Calculator on listing detail page.
  const emiBox = document.getElementById("emiCalculator");
  if (emiBox) {
    const price = parseFloat(emiBox.dataset.price || "0");
    const downInput = document.getElementById("emiDownPct");
    const rateInput = document.getElementById("emiRate");
    const tenureInput = document.getElementById("emiTenure");
    const outputEl = document.getElementById("emiMonthly");
    const loanEl = document.getElementById("emiLoanAmount");

    const formatINR = (num) => {
      if (!Number.isFinite(num) || num <= 0) return "₹0";
      return "₹" + Math.round(num).toLocaleString("en-IN");
    };

    const recalc = () => {
      const downPct = Math.min(Math.max(parseFloat(downInput.value) || 0, 0), 90);
      const annualRate = Math.max(parseFloat(rateInput.value) || 0, 0);
      const months = Math.max(parseInt(tenureInput.value, 10) || 12, 1);
      const principal = price * (1 - downPct / 100);
      const r = annualRate / 12 / 100;
      const emi = r === 0
        ? principal / months
        : (principal * r * Math.pow(1 + r, months)) / (Math.pow(1 + r, months) - 1);
      if (loanEl) loanEl.textContent = formatINR(principal);
      if (outputEl) outputEl.textContent = formatINR(emi) + "/mo";
    };

    [downInput, rateInput, tenureInput].forEach((el) => {
      if (el) el.addEventListener("input", recalc);
    });
    recalc();
  }
});
