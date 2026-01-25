import { app } from "../../scripts/app.js";

app.registerExtension({
    name: "topMenu",
    
    async setup() {
      // 这里是扩展初始化代码
    },
    
    async beforeRegisterNodeDef(nodeType, nodeData, app) {
      // 节点注册前的钩子
    },
    
    async init() {
      // 创建一个与菜单项风格一致的按钮
      const topMenuItem = document.createElement("div");
      topMenuItem.className = "p-menuitem";
      topMenuItem.style.display = "inline-block";
      
      const topLink = document.createElement("a");
      topLink.className = "p-menuitem-link";
      topLink.style.padding = "0.75rem 1.25rem";
      topLink.style.cursor = "pointer";
      
      const topLabel = document.createElement("span");
      topLabel.className = "p-menuitem-text";
      topLabel.textContent = "T8star-Aix(免费整合包)";
      
      topLink.appendChild(topLabel);
      topMenuItem.appendChild(topLink);
      
      // 获取菜单容器
      const menuContainer = document.querySelector(".comfyui-menu");
      if (menuContainer) {
        // 找到第一个菜单项容器
        const menubar = menuContainer.querySelector(".p-menubar");
        if (menubar) {
          const menuList = menubar.querySelector(".p-menubar-root-list");
          if (menuList) {
            // 在菜单列表的开头插入我们的菜单项
            menuList.insertBefore(topMenuItem, menuList.firstChild);
          }
        }
      }


      // 创建 tooltip 卡片元素
      const tooltip = document.createElement("div");
      tooltip.innerHTML = `
        <div style="
          font-weight: bold;
          margin-bottom: 4px;
          font-size: 14px;
        ">联系方式</div>
        <div style="font-size: 13px;">B站：https://space.bilibili.com/385085361</div>
        <div style="font-size: 13px;">Youtube：https://www.youtube.com/@T8star-Aix</div>
        <div style="font-size: 13px;">这是免费的，如果遇到倒卖的，请立即退款投诉</div>
      `;
      tooltip.style.position = "absolute";
      tooltip.style.background = "#fff";
      tooltip.style.color = "#222";
      tooltip.style.padding = "16px 20px";
      tooltip.style.borderRadius = "10px";
      tooltip.style.boxShadow = "0 4px 16px rgba(0,0,0,0.18)";
      tooltip.style.fontSize = "13px";
      tooltip.style.whiteSpace = "nowrap";
      tooltip.style.display = "none";
      tooltip.style.zIndex = "9999";
      tooltip.style.border = "1px solid #eee";
      document.body.appendChild(tooltip);

      let tooltipVisible = false;
      let hideTimeout = null;

      // 显示卡片
      function showTooltip() {
        clearTimeout(hideTimeout);
        tooltip.style.display = "block";
        const rect = topLink.getBoundingClientRect();
        tooltip.style.left = rect.left + "px";
        tooltip.style.top = (rect.bottom + 8) + "px";
        tooltipVisible = true;
      }

      // 隐藏卡片
      function hideTooltip() {
        hideTimeout = setTimeout(() => {
          tooltip.style.display = "none";
          tooltipVisible = false;
        }, 120); // 延迟隐藏，避免快速移动时闪烁
      }

      // 鼠标进入按钮
      topLink.addEventListener("mouseenter", showTooltip);
      // 鼠标离开按钮
      topLink.addEventListener("mouseleave", hideTooltip);
      // 鼠标进入卡片
      tooltip.addEventListener("mouseenter", showTooltip);
      // 鼠标离开卡片
      tooltip.addEventListener("mouseleave", hideTooltip);
    }
  });