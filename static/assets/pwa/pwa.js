(() => {
    "use strict";
    const appleMobile = /iPhone|iPad|iPod/.test(navigator.userAgent) ||
        (/Mac/.test(navigator.platform) && navigator.maxTouchPoints > 1);
    const standalone = matchMedia("(display-mode: standalone)").matches ||
        navigator.standalone === true;
    if (!appleMobile || standalone) return;
    const host = document.querySelector(".sidebar.left-sidebar") || document.querySelector("main");
    if (!host) return;
    const panel = document.createElement("aside");
    panel.className = "techfor-pwa";
    const isThai = document.documentElement.lang.toLowerCase().startsWith("th");
    panel.textContent = isThai
        ? "ติดตั้งบน iPhone หรือ iPad: เปิดเมนูแชร์ เลือก «เพิ่มไปยังหน้าจอโฮม» แล้วเปิด TECHFOR จากไอคอน"
        : "On iPhone or iPad, open the Share menu, choose Add to Home Screen, then open TECHFOR from its icon.";
    const header = host.querySelector(":scope > header");
    if (header) header.after(panel);
    else host.prepend(panel);
})();
