// ComfyUI/custom_nodes/ComfyUI-ModelChecker/web/extension.js

console.log("[ComfyUI-ModelChecker] loaded early");

let MODEL_TYPE_MAP = {};

let modelMappingPromise = null;


if (window.ComfyUI_ModelChecker_Registered) {
    console.warn("[ComfyUI-ModelChecker] ⚠️ Already registered, skipping.");
} else {
    registerExtension();
}

function ensureModelMappingLoaded() {
    if (!modelMappingPromise) {
        modelMappingPromise = get_model_mapping();
    }
    return modelMappingPromise;
}


function registerExtension() {
    if (window.app?.registerExtension) {
        doRegister();
    } else {
        console.log("[ComfyUI-ModelChecker] Waiting for 'app'...");
        const timer = setInterval(() => {
            if (window.app?.registerExtension) {
                clearInterval(timer);
                console.log("[ComfyUI-ModelChecker] ✅ 'app' found, registering extension...");
                doRegister();
		startWebSocketPing();
            }
        }, 10);
    }
}



function doRegister() {
    try {
        window.checkMissingModels = async function(graphData) {
              await checkMissingModels(graphData); // 调用实际逻辑
        };
        ensureModelMappingLoaded();
        /*
        window.app.registerExtension({
            name: "Comfy.ModelChecker",
            version: "1.2.0",

            async loadedGraphData(graphData) {
                console.log("🟢【HOOK】loadedGraphData triggered", graphData);
                await checkMissingModels(graphData);
            },

            setup() {
                console.log("✅【setup】Plugin setup started");
                setTimeout(async () => {
                    console.log("⏳【FALLBACK】Checking current graph in setup...");
                    const graphData = window.app.graph.serialize();
		            get_model_mapping();
                    await checkMissingModels(graphData);
                }, 600);
            }
        });
        console.log("✅【SUCCESS】Extension registered successfully!");

        setTimeout(async () => {
            console.log("🔥【IMMEDIATE CHECK】Starting immediate model check...");
            if (!window.app?.graph) {
                console.warn("❌ app.graph not available");
                return;
            }
            const graphData = window.app.graph.serialize();
	    console.log(JSON.stringify(graphData));
            await checkMissingModels(graphData);
        }, 400);
        */
        window.ComfyUI_ModelChecker_Registered = true;

    } catch (e) {
        console.error("❌ Failed to register extension:", e);
    }
}



function startWebSocketPing() {
    const PING_INTERVAL = 60 * 1000;

    if (window.ComfyUI_ModelChecker_WS_Ping) {
        console.debug("🟡 WS Ping already started");
        return;
    }
    window.ComfyUI_ModelChecker_WS_Ping = true;

    console.log("✅ WebSocket 心跳已启动，使用路径: app.api.socket");

    setInterval(() => {
        const ws = window.app?.api?.socket;
        if (ws && ws.readyState === WebSocket.OPEN) {
            try {
                ws.send(JSON.stringify({
                    type: "comfy.ping",
                    data: { 
                        t: Date.now(), 
                        from: "model-checker" 
                    }
                }));
                console.debug("🟢 Sent WS ping via app.api.socket");
            } catch (e) {
                console.warn("🟡 WS send failed:", e);
            }
        } else {
            console.debug("⚪ WebSocket not open", { 
                readyState: ws?.readyState, 
                hasWs: !!ws 
            });
        }
    }, PING_INTERVAL);
}



async function get_model_mapping() {
    try {
        const response = await fetch("/custom_node/model/get_model_mapping", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
        });

        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }

        const data = await response.json();
        MODEL_TYPE_MAP = data;

        console.log("Pretty print:", JSON.stringify(MODEL_TYPE_MAP, null, 2));

    } catch (error) {
        console.error("❌ 获取模型映射失败:", error);
    }
}


async function checkMissingModels(graphData) {
    await ensureModelMappingLoaded();
    const missing = []; 
    const checkedModels = new Set();

    // 输入校验
    if (!graphData?.nodes || !Array.isArray(graphData.nodes)) {
        console.warn("🟡 No valid nodes found in graph data");
        return;
    }

    const MODEL_EXTENSIONS = [
        '.safetensors',
        '.ckpt',
        '.pth',
        '.pt',
        '.bin'
    ];


    function extractFilename(path) {
    if (typeof path !== 'string') return null;
    const clean = path.split('?')[0].trim();
    if (!clean) return null;


    const match = clean.match(/[/\\]([^/\\]+\.(safetensors|ckpt|pth|pt|bin))$/i);

    if (match) {
        return match[1];
    }

    const extMatch = /\.(safetensors|ckpt|pth|pt|bin)$/i.test(clean);
    if (extMatch) {
        return clean;
    }

    return null;
}

function getModelInfo(node, filename) {
    // Level 1: 在 node.properties.models 中查找 name 匹配 filename 的 model
    if (node.properties?.models && Array.isArray(node.properties.models)) {
        const matchedModel = node.properties.models.find(model =>
            model.name === filename
        );

        if (matchedModel && typeof matchedModel.directory === 'string' && matchedModel.directory.trim().length > 0) {
            const trimmedDir = matchedModel.directory.trim();
            return {
                type: trimmedDir,
                directory: trimmedDir
            };
        }
    }

    // Level 2: 如果没找到对应 model，则 fallback 到 MODEL_TYPE_MAP[node.type]
    if (MODEL_TYPE_MAP?.[node.type]) {
        const mapEntry = MODEL_TYPE_MAP[node.type];
        return {
            type: mapEntry.type,
            directory: mapEntry.directory
        };
    }

    // Level 3: 都找不到 → 返回默认
    return { type: "upscale_models", directory: "upscale_models" };
}



    // 🔍 遍历所有节点
    for (const node of graphData.nodes) {
        const widgets = node.widgets_values;
        if (!Array.isArray(widgets)) continue;

        for (const value of widgets) {
            if (typeof value !== 'string') continue;


            const trimmed = value.trim();
            if (!trimmed) continue;


            // 检查是否以支持的模型后缀结尾
            const lowerValue = trimmed.toLowerCase();
            const hasValidExt = MODEL_EXTENSIONS.some(ext => lowerValue.endsWith(ext));
            if (!hasValidExt) continue;


            // 提取真实文件名
            const filename = extractFilename(trimmed);
            if (!filename){
		    console.debug("⏭️ Skipped non-model string:", trimmed);
		    continue;
            }

            // 去重：避免重复检测同一文件
            if (checkedModels.has(filename)) continue;
            checkedModels.add(filename);

	
            // 获取模型信息（核心逻辑）
            const modelInfo = getModelInfo(node, filename);

            // 如果无法确定类型和目录 → 跳过检测
            if (!modelInfo) {
                console.log(`⏭️ Skipping unknown model: ${filename} (no directory mapping found)`);
                continue;
            }

            // ✅ 发起模型存在性检查
            try {
                const checkUrl = new URL("/custom_node/model/exists", window.location.origin);
                checkUrl.searchParams.append("type", modelInfo.type);
                checkUrl.searchParams.append("filename", filename);

                const res = await fetch(checkUrl.toString());
                const data = await res.json();

                if (!data.exists) {
                    missing.push({
                        name: filename,           // 纯文件名
                        originalPath: trimmed,    // 原始路径（用于提示）
                        type: modelInfo.type,
                        directory: modelInfo.directory
                    });
                } else {
                    console.log(`✅ Model exists (${modelInfo.directory}): ${filename}`);
                }
            } catch (e) {
                console.error("❌ Model check failed:", filename, "Error:", e);
                // 出错时保守视为缺失
                missing.push({
                    name: filename,
                    originalPath: trimmed,
                    type: modelInfo.type,
                    directory: modelInfo.directory
                });
            }
        }
    }

    // 📢 显示结果
    if (missing.length > 0) {
         showMissingModels(missing);
    } else {
        console.log("🟢 All required models were found or skipped.");
    }
}




// =============================================
// 自定义弹窗：显示缺失模型 + 从NAS导入
// =============================================
// =============================================
// 自定义弹窗：显示缺失模型 + 真实进度条下载
// =============================================
// =============================================
// 新版弹窗：使用新的 UI 设计
// =============================================
function showMissingModels(missingModels) {
    if (document.getElementById("comfy-modelchecker-modal")) return;

    //const NAS_ROOT = "/wuying-pub/Comfyui";
    const HELP_DOC_URL = "https://docs-lincore.wuying.com/pre/zh/docs/guide/models/download-external-models/"; // 帮助文档链接

    // 持久化"不再提示"的模型
    const getSuppressedModels = () => {
        try {
            return new Set(JSON.parse(localStorage.getItem("comfy_suppressed_models") || "[]"));
        } catch (e) {
            return new Set();
        }
    };

    const addSuppressedModel = (name) => {
        const set = getSuppressedModels();
        set.add(name.toLowerCase());
        localStorage.setItem("comfy_suppressed_models", JSON.stringify([...set]));
    };
    const removeSuppressedModel = (name) => {
        const set = getSuppressedModels();
        const lowerName = name.toLowerCase();
        if (set.has(lowerName)) {
            set.delete(lowerName);
            localStorage.setItem("comfy_suppressed_models", JSON.stringify([...set]));
        }
    };

    const suppressedModels = getSuppressedModels();
    const filteredModels = missingModels.filter(model => !suppressedModels.has(model.name.toLowerCase()));
    if (filteredModels.length === 0) return;

    // 检查所有模型的可用性
    const modelsWithStatus = [];
    let checkPromises = filteredModels.map(async (model) => {
        const { name, type, directory } = model;
	const privatePath = `${directory}/${name}`;
        
        try {
            const res = await fetch("/custom_node/model/check", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ path: privatePath })
            });
            const data = await res.json();
            return { ...model, exists: data.exists, privatePath };
        } catch (e) {
            return { ...model, exists: false, privatePath };
        }
    });

    Promise.all(checkPromises).then(results => {
        const availableModels = results.filter(m => m.exists);
        const unavailableModels = results.filter(m => !m.exists);
        
        renderDialog(availableModels, unavailableModels);
    });

    function renderDialog(availableModels, unavailableModels) {
        // 主容器样式
        const backdrop = document.createElement("div");
        backdrop.id = "comfy-modelchecker-modal";
        Object.assign(backdrop.style, {
            position: "fixed",
            top: "0",
            left: "0",
            width: "100%",
            height: "100%",
            backgroundColor: "rgba(0,0,0,0.7)",
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            zIndex: "99999"
        });

        const container = document.createElement("div");
        Object.assign(container.style, {
            borderRadius: "4px",
            background: "#151617",
            boxShadow: "0px 6px 16px 0px rgba(0,0,0,0.08)",
            display: "flex",
            flexDirection: "column",
            width: "580px",
            maxHeight: "80vh",
            overflow: "hidden"
        });

        // Header
        const header = document.createElement("div");
        Object.assign(header.style, {
            display: "flex",
            flexDirection: "row",
            alignItems: "center",
            gap: "10px",
            padding: "16px 24px 8px 24px",
            minHeight: "48px"
        });

        const title = document.createElement("span");
        title.textContent = "缺失模型文件";
        Object.assign(title.style, {
            fontSize: "16px",
            fontWeight: "600",
            lineHeight: "24px",
            color: "#FFFFFF",
            flex: "1"
        });

        const closeIcon = document.createElement("img");
        closeIcon.src = "https://img.alicdn.com/imgextra/i3/6000000002116/O1CN01ZhA96T1RVBAEbiurV_!!6000000002116-2-gg_dtc.png";
        Object.assign(closeIcon.style, {
            width: "16px",
            height: "16px",
            cursor: "pointer"
        });
        closeIcon.onclick = () => document.body.removeChild(backdrop);

        header.appendChild(title);
        header.appendChild(closeIcon);

        // Content 容器（可滚动）
        const content = document.createElement("div");
        Object.assign(content.style, {
            display: "flex",
            flexDirection: "column",
            gap: "16px",
            padding: "24px 24px 36px 24px",
            overflowY: "auto",
            minHeight: "0"
        });

        // 信息提示框
        const infoBox = document.createElement("div");
        Object.assign(infoBox.style, {
            borderRadius: "4px",
            background: "#061438",
            display: "flex",
            gap: "4px",
            padding: "8px 16px",
            minHeight: "56px"
        });

        const infoIcon = document.createElement("img");
        infoIcon.src = "https://img.alicdn.com/imgextra/i1/6000000001664/O1CN01JZIAS61OAA9UjGTA6_!!6000000001664-2-gg_dtc.png";
        Object.assign(infoIcon.style, {
            width: "16px",
            height: "20px"
        });

        const infoText = document.createElement("span");
        infoText.textContent = '您的工作流文件缺失以下模型，请根据下方提示下载模型。下载完成后，需点击"重启工作流"后方可生效';
        Object.assign(infoText.style, {
            fontSize: "12px",
            fontWeight: "400",
            lineHeight: "20px",
            color: "#DEDEED",
            flex: "1"
        });

        infoBox.appendChild(infoIcon);
        infoBox.appendChild(infoText);
        content.appendChild(infoBox);

        // 第一部分：可下载的模型
        if (availableModels.length > 0) {
            const section1 = createSection(
                "在灵构模型库中检索到以下缺失模型，请点击立即下载",
                availableModels,
                true
            );
            content.appendChild(section1);
        }

        // 第二部分：不可下载的模型
        if (unavailableModels.length > 0) {
            const section2 = createSection(
                "在灵构模型库中未检索到以下缺失模型，请前往帮助文档查看下载方式",
                unavailableModels,
                false
            );
            content.appendChild(section2);
        }

        // Footer
        const footer = document.createElement("div");
        Object.assign(footer.style, {
            display: "flex",
            flexDirection: "row",
            padding: "16px 24px 24px 24px",
            justifyContent: "flex-end",
            alignItems: "center",
            gap: "8px",
            minHeight: "74px"
        });

        const cancelButton = document.createElement("div");
        Object.assign(cancelButton.style, {
            borderRadius: "8px",
            background: "#1F2024",
            padding: "6px 12px",
            cursor: "pointer",
            minWidth: "52px",
            display: "flex",
            justifyContent: "center",
            alignItems: "center"
        });

        const cancelButtonText = document.createElement("span");
        cancelButtonText.textContent = "关闭";
        Object.assign(cancelButtonText.style, {
            fontSize: "14px",
            fontWeight: "400",
            lineHeight: "22px",
            color: "#FFFFFF"
        });
        cancelButton.appendChild(cancelButtonText);
        cancelButton.onclick = () => document.body.removeChild(backdrop);

        const confirmButton = document.createElement("div");
        Object.assign(confirmButton.style, {
            borderRadius: "8px",
            background: "#3391FF",
            padding: "6px 16px",
            cursor: "pointer",
            minWidth: "102px",
            display: "flex",
            justifyContent: "center",
            alignItems: "center"
        });

        const confirmButtonText = document.createElement("span");
        confirmButtonText.textContent = "重启工作流";
        Object.assign(confirmButtonText.style, {
            fontSize: "14px",
            fontWeight: "400",
            lineHeight: "22px",
            color: "#FFFFFF"
        });
        confirmButton.appendChild(confirmButtonText);
        confirmButton.onclick = () => location.reload();

        footer.appendChild(cancelButton);
        footer.appendChild(confirmButton);

        container.appendChild(header);
        container.appendChild(content);
        container.appendChild(footer);
        backdrop.appendChild(container);
        document.body.appendChild(backdrop);
    }

    function createSection(sectionTitle, models, isDownloadable) {
        const section = document.createElement("div");
        Object.assign(section.style, {
            display: "flex",
            flexDirection: "column",
            gap: "8px"
        });

        // Section Header
        const sectionHeader = document.createElement("div");
        Object.assign(sectionHeader.style, {
            display: "flex",
            justifyContent: "space-between",
            alignItems: "center",
            minHeight: "22px"
        });

        const sectionTitleEl = document.createElement("span");
        sectionTitleEl.textContent = sectionTitle;
        Object.assign(sectionTitleEl.style, {
            fontSize: "14px",
            fontWeight: "400",
            lineHeight: "22px",
            color: "#DEDEED"
        });

        sectionHeader.appendChild(sectionTitleEl);
        section.appendChild(sectionHeader);

        // Model List
        const modelList = document.createElement("div");
        Object.assign(modelList.style, {
            borderRadius: "8px",
            background: "#1F2024",
            display: "flex",
            flexDirection: "column",
            overflow: "hidden"
        });

        models.forEach((model, index) => {
            const isLast = index === models.length - 1;
            const modelItem = isDownloadable 
                ? createDownloadableModelItem(model, isLast)
                : createHelpModelItem(model, isLast);
            modelList.appendChild(modelItem);
        });

        section.appendChild(modelList);
        return section;
    }

    function createDownloadableModelItem(model, isLast) {
        const { name, type, privatePath } = model;

        const modelItem = document.createElement("div");
        Object.assign(modelItem.style, {
            background: "#1F2024",
            borderBottom: isLast ? "none" : "1px solid #353539",
            display: "flex",
            flexDirection: "column",
            gap: "12px",
            padding: "16px",
            minHeight: "66px"
        });

        // 第一行：模型名称 + 按钮
        const topRow = document.createElement("div");
        Object.assign(topRow.style, {
            display: "flex",
            flexDirection: "row",
            gap: "16px",
            alignItems: "center"
        });

        const modelInfo = document.createElement("div");
        Object.assign(modelInfo.style, {
            display: "flex",
            flexDirection: "row",
            gap: "8px",
            alignItems: "center",
            flex: "1",
            minWidth: "0"  // 关键：允许 flex 子元素收缩
        });

        const modelName = document.createElement("span");
        modelName.textContent = name;
        modelName.title = name;  // 悬停显示完整名称
        Object.assign(modelName.style, {
            fontSize: "15px",
            fontWeight: "400",
            lineHeight: "24px",
            color: "#FFFFFF",
            overflow: "hidden",
            textOverflow: "ellipsis",
            whiteSpace: "nowrap",
            flex: "1",           // 允许伸缩
            minWidth: "0",       // 关键：允许收缩到0以下
            maxWidth: "100%"     // 添加最大宽度限制
        });

        const modelIcon = document.createElement("img");
        modelIcon.src = "https://img.alicdn.com/imgextra/i1/6000000003373/O1CN01sbqzIN1amt1pqRtOj_!!6000000003373-2-gg_dtc.png";
        Object.assign(modelIcon.style, {
            width: "18px",
            height: "18px",
            flexShrink: "0",
            cursor: "pointer"
        });
        modelIcon.title = "复制模型名称";
        modelIcon.onclick = () => {
            navigator.clipboard.writeText(name).then(() => {
                alert("已复制模型名称");
            });
        };

        modelInfo.appendChild(modelName);
        modelInfo.appendChild(modelIcon);

        const downloadButton = document.createElement("div");
        Object.assign(downloadButton.style, {
            borderRadius: "8px",
            background: "#29292E",
            padding: "6px 12px",
            cursor: "pointer",
            minWidth: "80px",
            display: "flex",
            justifyContent: "center",
            alignItems: "center"
        });

        const downloadButtonText = document.createElement("span");
        downloadButtonText.textContent = "立即下载";
        Object.assign(downloadButtonText.style, {
            fontSize: "14px",
            fontWeight: "400",
            lineHeight: "22px",
            color: "#3391FF"
        });

        downloadButton.appendChild(downloadButtonText);

        topRow.appendChild(modelInfo);
        topRow.appendChild(downloadButton);

        // 进度条容器（初始隐藏）
        const progressContainer = document.createElement("div");
        Object.assign(progressContainer.style, {
            display: "none",
            flexDirection: "row",
            alignItems: "center",
            gap: "8px"
        });

        // Loading 图标
        const loadingIcon = document.createElement("div");
        loadingIcon.innerHTML = `
            <svg width="16" height="16" viewBox="0 0 16 16" style="animation: spin 1s linear infinite;">
                <circle cx="8" cy="8" r="6" stroke="#3391FF" stroke-width="2" fill="none" 
                        stroke-dasharray="31.4" stroke-dashoffset="0" opacity="0.3"/>
                <circle cx="8" cy="8" r="6" stroke="#3391FF" stroke-width="2" fill="none" 
                        stroke-dasharray="31.4" stroke-dashoffset="7.85" stroke-linecap="round"/>
            </svg>
        `;
        
        // 添加旋转动画
        if (!document.getElementById('loading-animation-style')) {
            const style = document.createElement('style');
            style.id = 'loading-animation-style';
            style.textContent = `
                @keyframes spin {
                    0% { transform: rotate(0deg); }
                    100% { transform: rotate(360deg); }
                }
            `;
            document.head.appendChild(style);
        }

        // 进度条
        const progressBarWrapper = document.createElement("div");
        Object.assign(progressBarWrapper.style, {
            flex: "1",
            height: "8px",
            borderRadius: "4px",
            background: "#2A2A2E",
            overflow: "hidden"
        });

        const progressBar = document.createElement("div");
        Object.assign(progressBar.style, {
            width: "0%",
            height: "100%",
            background: "#3391FF",
            transition: "width 0.3s ease",
            borderRadius: "4px"
        });

        progressBarWrapper.appendChild(progressBar);

        // 进度文字
        const progressText = document.createElement("span");
        progressText.textContent = "下载中0%";
        Object.assign(progressText.style, {
            fontSize: "14px",
            fontWeight: "400",
            lineHeight: "22px",
            color: "#DEDEED",
            minWidth: "80px",
            whiteSpace: "nowrap"
        });

        progressContainer.appendChild(loadingIcon);
        progressContainer.appendChild(progressBarWrapper);
        progressContainer.appendChild(progressText);

        // 按钮点击事件
        downloadButton.onclick = async () => {
            if (downloadButton.dataset.downloading === "true") return;
            downloadButton.dataset.downloading = "true";
            
            // 隐藏按钮，显示进度条
            downloadButton.style.display = "none";
            progressContainer.style.display = "flex";

            try {
                const copyRes = await fetch("/custom_node/model/download", {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({
                        path: privatePath,
                        type,
                        filename: name
                    })
                });

                const copyData = await copyRes.json();
                if (!copyRes.ok || !copyData.success || !copyData.task_id) {
                    throw new Error(copyData.error || "启动失败");
                }

                // 启动进度轮询（传入进度条元素）
                pollDownloadProgressWithBar(
                    copyData.task_id, 
                    copyData.total_size, 
                    progressBar,
                    progressText,
                    loadingIcon,
                    () => {
                        // 完成回调
                        progressText.textContent = "✓ 下载完成";
                        progressBar.style.background = "#3391FF";
                        loadingIcon.style.display = "none";
                    }
                );

            } catch (e) {
                console.error("下载失败:", e);
                alert(`下载失败: ${e.message}`);
                // 恢复按钮显示
                downloadButton.style.display = "flex";
                progressContainer.style.display = "none";
                downloadButton.dataset.downloading = "false";
            }
        };

        modelItem.appendChild(topRow);
        modelItem.appendChild(progressContainer);
        return modelItem;
    }

    function createHelpModelItem(model, isLast) {
        const { name } = model;

        const modelItem = document.createElement("div");
        Object.assign(modelItem.style, {
            background: "#1F2024",
            borderBottom: isLast ? "none" : "1px solid #353539",
            display: "flex",
            flexDirection: "column",
            gap: "8px",
            padding: "16px",
            height: "86px"
        });

        const topRow = document.createElement("div");
        Object.assign(topRow.style, {
            display: "flex",
            justifyContent: "space-between",
            alignItems: "center",
            gap: "8px",
            minWidth: "0"  // 允许子元素收缩
        });

        const modelInfo = document.createElement("div");
        Object.assign(modelInfo.style, {
            display: "flex",
            gap: "8px",
            alignItems: "center",
            flex: "1",      // 允许伸缩
            minWidth: "0"   // 允许收缩
        });

        const modelName = document.createElement("span");
        modelName.textContent = name;
        modelName.title = name;  // 悬停显示完整名称
        Object.assign(modelName.style, {
            fontSize: "15px",
            fontWeight: "400",
            lineHeight: "24px",
            color: "#FFFFFF",
            overflow: "hidden",
            textOverflow: "ellipsis",
            whiteSpace: "nowrap",
            flex: "1",           // 允许伸缩
            minWidth: "0",       // 允许收缩到0以下
            maxWidth: "100%"     // 添加最大宽度限制
        });

        const modelIcon = document.createElement("img");
        modelIcon.src = "https://img.alicdn.com/imgextra/i1/6000000003373/O1CN01sbqzIN1amt1pqRtOj_!!6000000003373-2-gg_dtc.png";
        Object.assign(modelIcon.style, {
            width: "18px",
            height: "18px",
            flexShrink: "0",  // 防止图标被压缩
            cursor: "pointer"
        });
        modelIcon.title = "复制模型名称";
        modelIcon.onclick = () => {
            navigator.clipboard.writeText(name).then(() => {
                alert("已复制模型名称");
            });
        };

        modelInfo.appendChild(modelName);
        modelInfo.appendChild(modelIcon);

        const helpLink = document.createElement("div");
        Object.assign(helpLink.style, {
            display: "flex",
            gap: "2px",
            alignItems: "center",
            cursor: "pointer",
            flexShrink: "0",      // 防止链接被压缩
            whiteSpace: "nowrap"  // 防止换行
        });

        const helpLinkText = document.createElement("span");
        helpLinkText.textContent = "查看模型下载帮助文档";
        Object.assign(helpLinkText.style, {
            fontSize: "14px",
            fontWeight: "400",
            lineHeight: "22px",
            color: "#3391FF",
            whiteSpace: "nowrap"  // 防止文字换行
        });

        const helpIcon = document.createElement("img");
        helpIcon.src = "https://img.alicdn.com/imgextra/i3/6000000004232/O1CN01yjVb7M1h8JFWQMqXI_!!6000000004232-2-gg_dtc.png";
        Object.assign(helpIcon.style, {
            width: "18px",
            height: "18px"
        });

        helpLink.appendChild(helpLinkText);
        helpLink.appendChild(helpIcon);
        helpLink.onclick = () => window.open(HELP_DOC_URL, "_blank");

        topRow.appendChild(modelInfo);
        topRow.appendChild(helpLink);

        const checkboxContainer = document.createElement("div");
        Object.assign(checkboxContainer.style, {
            display: "flex",
            alignItems: "center",
            height: "22px"
        });

        const checkboxWrapper = document.createElement("div");
        Object.assign(checkboxWrapper.style, {
            display: "flex",
            alignItems: "center",
            gap: "8px"
        });

        const checkbox = document.createElement("input");
        checkbox.type = "checkbox";
        checkbox.id = `suppress-${name.toLowerCase()}`;
        Object.assign(checkbox.style, {
            width: "16px",
            height: "16px",
            cursor: "pointer"
        });

        const checkboxText = document.createElement("span");
        checkboxText.textContent = "不再提醒";
        Object.assign(checkboxText.style, {
            fontSize: "14px",
            fontWeight: "400",
            lineHeight: "22px",
            color: "#A0A0AD",
            cursor: "pointer"
        });
        checkboxText.onclick = () => checkbox.click();

        checkbox.onchange = () => {
            if (checkbox.checked) {
                addSuppressedModel(name);
                modelName.style.opacity = "0.6";
                checkboxText.style.color = "#666";
                //modelItem.style.display = "none";
            }else {
                removeSuppressedModel(name);
                modelName.style.opacity = "1";
                checkboxText.style.color = "#A0A0AD";
            }
        };

        checkboxWrapper.appendChild(checkbox);
        checkboxWrapper.appendChild(checkboxText);
        checkboxContainer.appendChild(checkboxWrapper);

        modelItem.appendChild(topRow);
        modelItem.appendChild(checkboxContainer);
        return modelItem;
    }

    function pollDownloadProgress(task_id, total_size, textEl, onComplete) {
        const totalMB = (total_size / 1e6).toFixed(1);
        const pollInterval = setInterval(async () => {
            try {
                const res = await fetch(`/custom_node/model/progress?task_id=${task_id}`);
                const progress = await res.json();

                const copiedMB = (progress.copied / 1e6).toFixed(1);
                const percent = progress.total > 0 ? Math.round((progress.copied / progress.total) * 100) : 0;

                textEl.textContent = `${percent}%`;

                if (progress.status === "success") {
                    clearInterval(pollInterval);
                    
                    // 触发目录扫描
                    fetch('/folder_paths/rescan', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({
                            "folders": ["checkpoints", "loras", "vae", "controlnet", "upscale_models"]
                        })
                    }).catch(console.warn);

                    if (onComplete) onComplete();
                } else if (progress.status === "error") {
                    clearInterval(pollInterval);
                    textEl.textContent = "失败";
                    alert(`下载失败: ${progress.error || "未知错误"}`);
                }
            } catch (e) {
                console.error("获取进度失败:", e);
            }
        }, 300);
    }

    // 新版进度轮询函数：更新进度条
    function pollDownloadProgressWithBar(task_id, total_size, progressBar, progressText, loadingIcon, onComplete) {
        const pollInterval = setInterval(async () => {
            try {
                const res = await fetch(`/custom_node/model/progress?task_id=${task_id}`);
                const progress = await res.json();

                const percent = progress.total > 0 ? Math.round((progress.copied / progress.total) * 100) : 0;

                // 更新进度条宽度
                progressBar.style.width = `${percent}%`;
                
                // 更新进度文字
                progressText.textContent = `下载中${percent}%`;

                if (progress.status === "success") {
                    clearInterval(pollInterval);
                    
                    // 触发目录扫描
                    fetch('/folder_paths/rescan', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({
                            "folders": ["checkpoints", "loras", "vae", "controlnet", "upscale_models"]
                        })
                    }).catch(console.warn);

                    if (onComplete) onComplete();
                } else if (progress.status === "error") {
                    clearInterval(pollInterval);
                    progressText.textContent = "下载失败";
                    progressBar.style.background = "#d32f2f";
                    loadingIcon.style.display = "none";
                    alert(`下载失败: ${progress.error || "未知错误"}`);
                }
            } catch (e) {
                console.error("获取进度失败:", e);
            }
        }, 300);
    }
}


function showMissingModelsDialognew(missingModels) {
    if (document.getElementById("comfy-modelchecker-modal")) return;

    const NAS_ROOT = "/mnt/internal-nas/models";
    const MODA_URL_PREFIX = "https://www.modelscope.cn/models";

    // 持久化“不再提示”的模型（页面刷新后仍生效）
    const getSuppressedModels = () => {
        try {
            return new Set(JSON.parse(localStorage.getItem("comfy_suppressed_models") || "[]"));
        } catch (e) {
            return new Set();
        }
    };

    const addSuppressedModel = (name) => {
        const set = getSuppressedModels();
        set.add(name.toLowerCase());
        localStorage.setItem("comfy_suppressed_models", JSON.stringify([...set]));
    };
    const removeSuppressedModel = (name) => {
        const set = getSuppressedModels();
        const lowerName = name.toLowerCase();
        if (set.has(lowerName)) {
            set.delete(lowerName);
            localStorage.setItem("comfy_suppressed_models", JSON.stringify([...set]));
        }
    };

    const suppressedModels = getSuppressedModels();

    // 过滤掉已被“不再提示”的模型
    const filteredModels = missingModels.filter(model => !suppressedModels.has(model.name.toLowerCase()));
    if (filteredModels.length === 0) return; // 全部被抑制，不显示弹窗

    const backdrop = document.createElement("div");
    backdrop.id = "comfy-modelchecker-modal";
    Object.assign(backdrop.style, {
        position: "fixed", top: 0, left: 0, width: "100%", height: "100%",
        backgroundColor: "rgba(0,0,0,0.7)", display: "flex", alignItems: "center",
        justifyContent: "center", zIndex: 99999, fontFamily: "'Segoe UI', sans-serif"
    });

    const modal = document.createElement("div");
    Object.assign(modal.style, {
        backgroundColor: "#1e1e1e", color: "#ddd", padding: "24px", borderRadius: "12px",
        width: "90%", maxWidth: "640px", maxHeight: "80vh", overflowY: "auto",
        boxShadow: "0 8px 32px rgba(0,0,0,0.6)", border: "1px solid #333"
    });

    const title = document.createElement("h3");
    title.textContent = "⚠️ 缺少模型文件";
    title.style.marginTop = "0";
    title.style.color = "#ff6b6b";

    const desc = document.createElement("p");
    desc.innerHTML = `以下模型在您的工作流中被引用，但在本地未找到。`;
    desc.style.fontSize = "0.95em";
    desc.style.lineHeight = "1.5";
    desc.style.color = "#bbb";

    const list = document.createElement("ul");
    list.style.listStyle = "none";
    list.style.padding = "0";
    list.style.margin = "16px 0";

    filteredModels.forEach(model => {
        const { name, type, directory } = model;
        const privatePath = `${NAS_ROOT}/${directory}/${name}`;
        const modelNameKey = name.toLowerCase();

        let downloadUrl = `${MODA_URL_PREFIX}`.replace(/\/+/g, '/').replace('/_/model/_/', '/_/');

        const li = document.createElement("li");
        li.style.margin = "12px 0";
        li.style.padding = "12px";
        li.style.backgroundColor = "#2a2a2a";
        li.style.borderRadius = "6px";
        li.style.borderLeft = "4px solid #007acc";
        li.style.display = "flex";
        li.style.flexDirection = "column";
        li.style.gap = "10px";

        // --- 第一行：名称 + 状态图标 + 操作按钮 ---
        const header = document.createElement("div");
        header.style.display = "flex";
        header.style.justifyContent = "space-between";
        header.style.alignItems = "center";
        header.style.flexWrap = "nowrap";
        header.style.gap = "10px";

        // 左侧：名称 + 圆形状态图标
        const nameContainer = document.createElement("div");
        nameContainer.style.display = "flex";
        nameContainer.style.alignItems = "center";
        nameContainer.style.gap = "8px";
        nameContainer.style.flex = "1";

        const nameEl = document.createElement("strong");
        nameEl.textContent = name;
        nameEl.style.wordBreak = "break-all";
        nameEl.style.fontSize = "1em";

        const statusIcon = document.createElement("span");
        statusIcon.style.width = "12px";
        statusIcon.style.height = "12px";
        statusIcon.style.borderRadius = "50%";
        statusIcon.style.backgroundColor = "#aaa"; // 默认灰色
        statusIcon.style.flexShrink = "0";

        nameContainer.appendChild(nameEl);
        nameContainer.appendChild(statusIcon);

        // 右侧：操作按钮
        const actionBtn = document.createElement("button");
        actionBtn.style.padding = "6px 12px";
        actionBtn.style.fontSize = "0.85em";
        actionBtn.style.fontWeight = "bold";
        actionBtn.style.border = "none";
        actionBtn.style.borderRadius = "4px";
        actionBtn.style.cursor = "pointer";
        actionBtn.style.minWidth = "100px";
        actionBtn.style.height = "fit-content";

        header.appendChild(nameContainer);
        header.appendChild(actionBtn);
        li.appendChild(header);

        // --- “不再提示”复选框 ---
        const suppressRow = document.createElement("div");
        suppressRow.style.display = "flex";
        suppressRow.style.alignItems = "center";
        suppressRow.style.gap = "6px";
        suppressRow.style.fontSize = "0.8em";
        suppressRow.style.color = "#999";

        const suppressCheck = document.createElement("input");
        suppressCheck.type = "checkbox";
        suppressCheck.id = `suppress-${modelNameKey}`;
        suppressCheck.style.margin = "0";

        const suppressLabel = document.createElement("label");
        suppressLabel.htmlFor = `suppress-${modelNameKey}`;
        suppressLabel.textContent = "不再提示";

        suppressRow.appendChild(suppressCheck);
        suppressRow.appendChild(suppressLabel);
        li.appendChild(suppressRow);

        // --- 内联进度条容器 ---
        const progressContainer = document.createElement("div");
        progressContainer.style.display = "none";
        progressContainer.style.padding = "8px";
        progressContainer.style.backgroundColor = "#252525";
        progressContainer.style.borderRadius = "6px";
        progressContainer.style.fontSize = "0.85em";

        progressContainer.innerHTML = `
            <div style="display:flex;justify-content:space-between;margin-bottom:4px;">
                <span id="progress-text">准备中...</span>
            </div>
            <progress id="rt-bar" value="0" max="100" style="
                width:100%;
                height:14px;
                border-radius:7px;
                border:1px solid #444;
            "></progress>
        `;

        const progressBar = progressContainer.querySelector("#rt-bar");
        const progressText = progressContainer.querySelector("#progress-text");

        // 注入自定义样式让进度条更明显
        const style = document.createElement('style');
        style.textContent = `
            #rt-bar::-webkit-progress-bar { background-color: #333; }
            #rt-bar::-webkit-progress-value { background-color: #007acc; border-radius: 7px; }
            #rt-bar.success::-webkit-progress-value { background-color: #00cc88; }
        `;
        document.head.appendChild(style);

        li.appendChild(progressContainer);

        // --- 检查模型是否存在 ---
        fetch("/custom_node/model/check", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ path: privatePath })
        })
        .then(res => res.json())
        .then(data => {
            if (data.exists) {
                actionBtn.textContent = "📥 立即下载";
                actionBtn.style.backgroundColor = "#007acc";
                actionBtn.style.color = "white";

                actionBtn.onclick = async () => {
                    if (actionBtn.disabled) return;
                    actionBtn.disabled = true;
                    actionBtn.textContent = "导入中...";

                    // 显示进度条
                    progressContainer.style.display = "block";
                    progressText.textContent = "导入中...";

                    try {
                        const copyRes = await fetch("/custom_node/model/download", {
                            method: "POST",
                            headers: { "Content-Type": "application/json" },
                            body: JSON.stringify({
                                path: privatePath,
                                type,
                                filename: name
                            })
                        });

                        const copyData = await copyRes.json();
                        if (!copyRes.ok || !copyData.success || !copyData.task_id) {
                            throw new Error(copyData.error || "启动失败");
                        }

                        // 启动内联进度轮询（无回调，不弹窗）
                        startInlineProgress(
                            copyData.task_id,
                            copyData.total_size,
                            progressBar,
                            progressText,
                            statusIcon,
                            actionBtn
                        );

                    } catch (e) {
                        console.error("导入失败:", e);
                        alert(`⚠️ 导入失败: ${e.message || "网络或权限错误"}`);
                        actionBtn.disabled = false;
                        actionBtn.textContent = "📥 重试";
                        statusIcon.style.backgroundColor = "#d32f2f";
                        progressText.textContent = "失败";
                    }
                };
            } else {
                actionBtn.textContent = "🌐 前往魔搭";
                actionBtn.style.backgroundColor = "#d97706";
                actionBtn.style.color = "white";
                actionBtn.onclick = () => window.open(downloadUrl, "_blank");
                statusIcon.style.display = "none";
            }
        })
        .catch(err => {
            console.error("检查失败:", err);
            actionBtn.textContent = "🌐 前往魔搭";
            actionBtn.style.backgroundColor = "#d97706";
            actionBtn.onclick = () => window.open(downloadUrl, "_blank");
            statusIcon.style.display = "none";
        });

        // 监听“不再提示”
        suppressCheck.onchange = () => {
            if (suppressCheck.checked) {
                addSuppressedModel(name);
                modelName.style.opacity = "0.6";
                checkboxText.style.color = "#666";
                //li.style.display = "none"; // 即时隐藏该项
            }
        };

        list.appendChild(li);
    });

    if (list.children.length === 0) {
        // 所有模型都被抑制，不显示弹窗
        return;
    }

    // --- 底部按钮行 ---
    const footer = document.createElement("div");
    footer.style.display = "flex";
    footer.style.justifyContent = "space-between";
    footer.style.alignItems = "center";
    footer.style.marginTop = "20px";

    const closeBtn = document.createElement("button");
    closeBtn.textContent = "关闭";
    closeBtn.style.padding = "10px 20px";
    closeBtn.style.fontSize = "1em";
    closeBtn.style.backgroundColor = "#444";
    closeBtn.style.color = "white";
    closeBtn.style.border = "none";
    closeBtn.style.borderRadius = "6px";
    closeBtn.style.cursor = "pointer";
    closeBtn.onclick = () => document.body.removeChild(backdrop);

    const refreshWorkflowBtn = document.createElement("button");
    refreshWorkflowBtn.textContent = "🔄 刷新工作流";
    refreshWorkflowBtn.style.padding = "10px 20px";
    refreshWorkflowBtn.style.fontSize = "1em";
    refreshWorkflowBtn.style.backgroundColor = "#007acc";
    refreshWorkflowBtn.style.color = "white";
    refreshWorkflowBtn.style.border = "none";
    refreshWorkflowBtn.style.borderRadius = "6px";
    refreshWorkflowBtn.style.cursor = "pointer";

    refreshWorkflowBtn.onclick = () => {
        location.reload();
    };

    footer.appendChild(closeBtn);
    footer.appendChild(refreshWorkflowBtn);
    modal.appendChild(title);
    modal.appendChild(desc);
    modal.appendChild(list);
    modal.appendChild(footer);
    backdrop.appendChild(modal);
    document.body.appendChild(backdrop);

    // 👇 内联进度函数 —— 不再触发任何 confirm 弹窗
    function startInlineProgress(task_id, total_size, bar, textEl, statusIcon, actionBtn) {
        const totalMB = (total_size / 1e6).toFixed(1);
        let pollInterval = null;

        pollInterval = setInterval(async () => {
            try {
                const res = await fetch(`/custom_node/model/progress?task_id=${task_id}`);
                const progress = await res.json();

                const copiedMB = (progress.copied / 1e6).toFixed(1);
                const percent = progress.total > 0 ? (progress.copied / progress.total) * 100 : 0;

                bar.value = Math.round(percent);
                textEl.textContent = `${copiedMB} MB / ${totalMB} MB (${Math.round(percent)}%)`;

                if (progress.status === "success") {
                    clearInterval(pollInterval);
                    bar.value = 100;
                    bar.classList.add("success"); // 触发绿色
                    textEl.textContent = "导入完成 ✓";
                    statusIcon.style.backgroundColor = "#00cc88"; // ✅ 绿色
                    actionBtn.disabled = false;
                    actionBtn.textContent = "✅ 已导入";

                    // 静默触发 ComfyUI 目录扫描
                    fetch('/folder_paths/rescan', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({
                            "folders": ["checkpoints", "loras", "vae", "controlnet", "upscale_models"]
                        })
                    }).catch(console.warn);

                } else if (progress.status === "error") {
                    clearInterval(pollInterval);
                    textEl.textContent = "失败";
                    bar.style.backgroundColor = "#d32f2f";
                    statusIcon.style.backgroundColor = "#d32f2f";
                    actionBtn.disabled = false;
                    actionBtn.textContent = "📥 重试";
                }
            } catch (e) {
                console.error("获取进度失败:", e);
            }
        }, 300);
    }
}


