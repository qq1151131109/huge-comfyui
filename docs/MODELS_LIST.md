# ComfyUI 工作流模型列表

本文档列出了 workflows 目录下所有工作流中使用的模型文件。

## 统计概览

| 模型类型 | 数量 | 存放目录 |
|----------|------|----------|
| DiffusionModel | 172 | `models/diffusion_models` |
| TextEncoder | 8 | `models/text_encoders` |
| VAE | 17 | `models/vae` |
| LoRA | 112 | `models/loras` |
| ControlNet | 23 | `models/controlnet` |
| CLIP | 1 | `models/clip` |
| CLIP_Vision | 5 | `models/clip_vision` |
| Upscaler | 4 | `models/upscale_models` |
| Redux | 2 | `models/style_models` |
| Other | 109 | `models/` |

---

## DiffusionModel 模型

**存放目录**: `models/diffusion_models`

| 模型文件 | 使用次数 | 工作流数 |
|----------|----------|----------|
| `FLUX/flux1-dev-kontext_fp8_scaled.safetensors` | 56 | 52 |
| `FLUX/flux1-dev-fp8.safetensors` | 51 | 42 |
| `qwen_2.5_vl_7b_fp8_scaled.safetensors` | 48 | 40 |
| `FLUX/FLUX.1-Turbo-Alpha 8步.safetensors` | 27 | 22 |
| `qwen_image_fp8_e4m3fn.safetensors` | 24 | 18 |
| `wan2.2_i2v_low_noise_14B_fp8_scaled.safetensors` | 22 | 13 |
| `wan2.2_i2v_high_noise_14B_fp8_scaled.safetensors` | 22 | 12 |
| `wan2.2_t2v_low_noise_14B_fp8_scaled.safetensors` | 21 | 15 |
| `Qwen-Image-Lightning-8steps-V1.1.safetensors` | 20 | 18 |
| `Wan2.2-Fun-A14B-InP-high-noise-MPS.safetensors` | 16 | 6 |
| `Wan2_1-I2V-14B-480P_fp8_e4m3fn.safetensors` | 15 | 13 |
| `Wan2_1-T2V-14B_fp8_e4m3fn.safetensors` | 13 | 9 |
| `WAN2.2/Wan2_2-I2V-A14B-HIGH_fp8_e4m3fn_scaled_KJ.safetensors` | 12 | 6 |
| `WAN2.2/Wan2_2-I2V-A14B-LOW_fp8_e4m3fn_scaled_KJ.safetensors` | 12 | 6 |
| `wan2.2_t2v_high_noise_14B_fp8_scaled.safetensors` | 11 | 7 |
| `black-forest-labs_FLUX.1-Fill-dev_flux1-fill-dev_fp8 (1).safetensors` | 11 | 11 |
| `Wan2.2-Fun-A14B-InP-low-noise-HPS2.1.safetensors` | 10 | 6 |
| `Wan2_1-I2V-14B-720P_fp8_e4m3fn.safetensors` | 10 | 6 |
| `Qwen/Qwen-Image-Edit-2509_fp8_e4m3fn.safetensors` | 10 | 10 |
| `WAN2.2/Wan2_2-T2V-A14B-LOW_fp8_e4m3fn_scaled_KJ.safetensors` | 8 | 6 |
| `wan2.1_t2v_14B_bf16(org).safetensors` | 8 | 4 |
| `pulid_flux_v0.9.1.safetensors` | 8 | 7 |
| `WAN2.2/smoothMixWan22I2VT2V_i2vHigh.safetensors` | 7 | 7 |
| `WAN2.2/Wan2_2-T2V-A14B_HIGH_fp8_e4m3fn_scaled_KJ.safetensors` | 7 | 5 |
| `WanVideo_2_1_Multitalk_14B_fp8_e4m3fn.safetensors` | 7 | 5 |
| `Wan2_1-VACE_module_14B_bf16.safetensors` | 6 | 5 |
| `WAN2.2/smoothMixWan22I2VT2V_i2vLow.safetensors` | 6 | 6 |
| `aniWan2114BFp8E4m3fn_i2v480pNew.safetensors` | 6 | 4 |
| `Qwen edit/qwen_image_edit_2511_fp8mixed.safetensors` | 6 | 4 |
| `uso-flux1-projector-v1.safetensors` | 6 | 3 |
| `wan2.2/lightx2v_I2V_14B_480p_cfg_step_distill_rank256_bf16.safetensors` | 6 | 3 |
| `remix/Wan2.2_Remix_NW_i2v_14b_high_lighting_v0.8.safetensors` | 6 | 3 |
| `remix/Wan2.2_Remix_NW_i2v_14b_low_lighting_v0.8.safetensors` | 6 | 3 |
| `wan2.2/衣服.safetensors` | 6 | 2 |
| `mistral_3_small_flux2_fp8.safetensors` | 6 | 6 |
| `FLUX/Flux_小红书真实风格丨日常照片丨极致逼真_V2.safetensors` | 6 | 6 |
| `FLUX/Wan2.1-Fun-14B-InP-MPS.safetensors` | 5 | 2 |
| `FusionX/Wan2.1_T2V_14B_FusionX_VACE-FP8_e4m3fn.safetensors` | 5 | 3 |
| `wan2114BFusionx_fusionxImage2video.safetensors` | 5 | 4 |
| `flux1-krea-dev-fp8.safetensors` | 5 | 3 |
| `WAN2.2/smoothMixWan22I2VT2V_t2vHigh.safetensors` | 5 | 4 |
| `FLUX/flux1-kontext-dev.safetensors` | 5 | 4 |
| `Wan2_1-InfiniteTalk-Single_fp8_e4m3fn_scaled_KJ.safetensors` | 5 | 5 |
| `Qwen/Qwen-Image-Edit-F2P.safetensors` | 5 | 5 |
| `qwen_3_4b.safetensors` | 5 | 5 |
| `wan2.2/韩国美女.safetensors` | 4 | 1 |
| `Qwen-Image-Edit-2511-Lightning-4steps-V1.0-fp32.safetensors` | 4 | 2 |
| `wan2.2_ti2v_5B_fp16.safetensors` | 4 | 2 |
| `qwen_image_edit_fp8_e4m3fn.safetensors` | 4 | 4 |
| `Qwen-Image-Lightning-8steps-V1.0.safetensors` | 3 | 2 |
| `Qwen/Qwen-Rapid-AIO-NSFW-v5.safetensors` | 3 | 2 |
| `wan2.1/guozi_fushiruyao_v2_wan-000020_comfy.safetensors` | 3 | 1 |
| `FLUX/removal_timestep_alpha-2-1740.safetensors` | 3 | 2 |
| `qwen_image_edit_2509_fp8_e4m3fn.safetensors` | 3 | 3 |
| `Qwen-Image-Lightning-4steps-V2.0-bf16.safetensors` | 3 | 3 |
| `pulid_flux_v0.9.0.safetensors` | 3 | 3 |
| `FLUX/Flux洗图神器.safetensors` | 3 | 3 |
| `FLUX/shou_xin.safetensors` | 3 | 2 |
| `remix/Wan2.2_Remix_N_t2v_14b_high_lighting_v1.0_dyno.safetensors` | 2 | 1 |
| `remix/Wan2.2_Remix_N_t2v_14b_low_lighting_v1.0.safetensors` | 2 | 1 |
| `wan2.2/哭泣-high.safetensors` | 2 | 1 |
| `Lynx/Wan2_1-T2V-14B-Lynx_lite_ip_layers_fp16.safetensors` | 2 | 1 |
| `Lynx/Wan2_1-T2V-14B-Lynx_full_ref_layers_fp16.safetensors` | 2 | 1 |
| `wan2.2_s2v_14B_fp8_scaled.safetensors` | 2 | 1 |
| `WAN2.2/Wan2_2-S2V-14B_fp8_e4m3fn_scaled_KJ.safetensors` | 2 | 1 |
| `Wan2_1-Wan-I2V-MAGREF-14B_fp8_e4m3fn.safetensors` | 2 | 1 |
| `Wan2_1_FantasyPortrait_fp16.safetensors` | 2 | 1 |
| `FLUX.1-Turbo-Alpha.safetensors` | 2 | 1 |
| `Qwen/yangmi(20轮).safetensors` | 2 | 1 |
| `wan2.2/slop_twerk_LowNoise_merged3_7_v2.safetensors` | 2 | 1 |
| `wan2.2/slop_twerk_HighNoise_merged3_7_v2.safetensors` | 2 | 1 |
| `FusionX/Wan14BT2VFusioniX_fp16_.safetensors` | 2 | 1 |
| `wan2.2/产品.safetensors` | 2 | 1 |
| `FLUX/flux-text-multisize.safetensors` | 2 | 1 |
| `wan2.2/Wan2.2 - I2V - Orgasm v2 - 14B_high_noise.safetensors` | 2 | 1 |
| `wan2.2/Wan2.2 - I2V - Orgasm v2 - 14B_low_noise.safetensors` | 2 | 1 |
| `wan2.2/延时摄影-high.safetensors` | 2 | 1 |
| `lightx2v/wan2.2_i2v_A14b_low_noise_scaled_fp8_e4m3_lightx2v_4step_comfyui.saf...` | 2 | 1 |
| `Wan2_2-Fun-Control-A14B-HIGH_fp8_e4m3fn_scaled_KJ.safetensors` | 2 | 1 |
| `Wan2_2-Fun-Control-A14B-LOW_fp8_e4m3fn_scaled_KJ.safetensors` | 2 | 1 |
| `flux1-krea-dev.safetensors` | 2 | 1 |
| `WAN2.2/Wan2_2_Fun_VACE_module_A14B_LOW_fp8_e4m3fn_scaled_KJ.safetensors` | 2 | 2 |
| `WAN2.2/Wan2_2_Fun_VACE_module_A14B_HIGH_fp8_e4m3fn_scaled_KJ.safetensors` | 2 | 2 |
| `Phantom-Wan-14B_fp8_e4m3fn.safetensors` | 2 | 2 |
| `wan2.2/WAN2.2-LowNoise_SmartphoneSnapshotPhotoReality_v3_by-AI_Characters.saf...` | 2 | 2 |
| `wan2.2/WAN2.2-HighNoise_SmartphoneSnapshotPhotoReality_v3_by-AI_Characters.sa...` | 2 | 2 |
| `flux2_klein/flux-2-klein-9b.safetensors` | 2 | 2 |
| `qwen_3_8b.safetensors` | 2 | 2 |
| `wan2/Wan2_2-T2V-A14B-LOW_fp8_e4m3fn_scaled_KJ.safetensors` | 2 | 2 |
| `WAN2.2_SmartphoneSnapshotPhotoReality_v5_by-AI_Characters_TRIGGER$amateur pho...` | 2 | 2 |
| `Qwen/Qwen-Edit-2509-Multiple-angles.safetensors` | 2 | 2 |
| `Qwen/Qwen-Image-Edit-2509-Lightning-4steps-V1.0-fp32.safetensors` | 2 | 2 |
| `flux2-pi-4steps.safetensors` | 2 | 2 |
| `flux\Neo\宝石氛围v2.safetensors` | 2 | 1 |
| `FLUX/majicflus_v10.safetensors` | 2 | 2 |
| `FLUX/F.1 皮肤纹理质感增强-去油_v1.safetensors` | 2 | 2 |
| `FLUX/pixelwave_flux1_dev_fp8_03.safetensors` | 2 | 2 |
| `FLUX/IllustrationJuanerGhibli_v20.safetensors` | 2 | 2 |
| `Wan21-WanMove_fp8_scaled_e4m3fn_KJ.safetensors` | 1 | 1 |
| `You can find both models [Here](https://huggingface.co/Comfy-Org/Wan_2.2_Comf...` | 1 | 1 |
| `Wan2_2-Animate-14B_fp8_e4m3fn_scaled_KJ.safetensors` | 1 | 1 |
| `mistral_3_small_flux2_bf16.safetensors` | 1 | 1 |
| `flux2_dev_fp8mixed.safetensors` | 1 | 1 |
| `flux2_berthe_morisot.safetensors` | 1 | 1 |
| `Qwen-Image-Edit-2511-Lightning-4steps-V1.0-bf16.safetensors` | 1 | 1 |
| `Wan2_1-FLF2V-14B-720P_fp8_e4m3fn.safetensors` | 1 | 1 |
| `VACE-Wan2.1-1.3B-Preview .safetensors` | 1 | 1 |
| `Wan2_1-I2V-ATI-14B_fp8_e4m3fn.safetensors` | 1 | 1 |
| `Wan2_1_kwai_recammaster_1_3B_step20000_bf16.safetensors` | 1 | 1 |
| `Wan2_1-MiniMaxRemover_1_3B_fp16.safetensors` | 1 | 1 |
| `Wan2_1-T2V-1_3B_fp8_e4m3fn.safetensors` | 1 | 1 |
| `Wan14BT2VFusioniX_Phantom_fp16.safetensors` | 1 | 1 |
| `Qwen image/qwen_image_2512_fp8_e4m3fn.safetensors` | 1 | 1 |
| `Qwen-Image-2512-Lightning-4steps-V1.0-fp32.safetensors` | 1 | 1 |
| `qwen/qwen-boreal-portraits-portraits-high-rank.safetensors` | 1 | 1 |
| `qwen/Kook_Qwen_V3极致真实.safetensors` | 1 | 1 |
| `wan2/wan2.2_t2v_low_noise_14B_fp8_scaled.safetensors` | 1 | 1 |
| `wan2/wan/wan2.2_i2v_A14b_high_noise_scaled_fp8_e4m3_lightx2v_4step_comfyui.sa...` | 1 | 1 |
| `wan2/wan/wan2.2_i2v_A14b_low_noise_scaled_fp8_e4m3_lightx2v_4step_comfyui.saf...` | 1 | 1 |
| `Wan21-14B-SCAIL-preview_fp8_e4m3fn_scaled_KJ.safetensors` | 1 | 1 |
| `Wan2.1/Wan21_I2V_SteadyDancer_fp16.safetensors` | 1 | 1 |
| `SCAIL/Wan21-14B-SCAIL-preview_comfy_bf16.safetensors` | 1 | 1 |
| `Wan21-OneToAllAnimation_fp16.safetensors` | 1 | 1 |
| `flux1-dev-kontext_fp8_scaled.safetensors` | 1 | 1 |
| `Qwen/qwen-edit-2509-plus-换装迁移_1.0.safetensors` | 1 | 1 |
| `flux\Flux_Skin_Detailer.safetensors` | 1 | 1 |
| `Flux/flux1-dev-kontext_fp8_scaled.safetensors` | 1 | 1 |
| `FLUX/ FLUX.1-Turbo-Alpha.safetensors` | 1 | 1 |
| `Qwen/Qwen-Image_EmotionalPhotography_v1.safetensors` | 1 | 1 |
| `Qwen/consistence_edit_v2.safetensors` | 1 | 1 |
| `Qwen/yangmi(35轮).safetensors` | 1 | 1 |
| `Qwen/Anime and Reality.safetensors` | 1 | 1 |
| `Qwen/中式美学海报.safetensors` | 1 | 1 |
| `Qwen/Qwen-Edit-Relight.safetensors` | 1 | 1 |
| `Qwen/clothtransfer_Transfer the outfit.safetensors` | 1 | 1 |
| `Qwen/extract-outfit_v3.safetensors` | 1 | 1 |
| `Qwen/Kook_Qwen_V3极致真实.safetensors` | 1 | 1 |
| `Qwen/Kook_千问写实_Kook_Qwen_V2美人版.safetensors` | 1 | 1 |
| `Qwen/qwen-edit-动漫转真人 表情身体强化_v1.safetensors` | 1 | 1 |
| `Qwen/consistence_edit_v1.safetensors` | 1 | 1 |
| `smoothMixWan2214BI2V_i2vV20High.safetensors` | 1 | 1 |
| `smoothMixWan2214BI2V_i2vV20Low.safetensors` | 1 | 1 |
| `smoothMixWan22I2VT2V_i2vHigh.safetensors` | 1 | 1 |
| `Wan2.2-Fun-A14B-InP-HIGH-MPS_resized_dynamic_avg_rank_21_bf16.safetensors` | 1 | 1 |
| `flux-multi-angles-v2-72poses-comfy.safetensors` | 1 | 1 |
| `qwen_image_edit_2509_bf16.safetensors` | 1 | 1 |
| `室内设计全屋订制家居_FLUX大模型_1.0.safetensors` | 1 | 1 |
| `室内设计中式餐厅flux模型_v1.0.safetensors` | 1 | 1 |
| `Qwen-Edit-2509-Multiple-angles.safetensors` | 1 | 1 |
| `Flux Fill dev - fp8_黑森林官方重绘模型_fp8_e4m3fn.safetensors` | 1 | 1 |
| `WAN2.2/Wan2_2-Animate-14B_fp8_scaled_e4m3fn_KJ_v2.safetensors` | 1 | 1 |
| `Qwen/Qwen-Image-Lightning-8steps-V2.0-bf16.safetensors` | 1 | 1 |
| `flux\日\flux-zg-light.safetensors` | 1 | 1 |
| `test\flux\rinv\rinv.safetensors` | 1 | 1 |
| `test\flux\neomj古风\neomj古风v9_15.safetensors` | 1 | 1 |
| `FLUX/GPT-4o风格丨全网爆火卡通3D盲盒手办玩具摆件_v1.0.safetensors` | 1 | 1 |
| `FLUX/HIRO照片转GPT-4o卡通人像形象_v1.0.safetensors` | 1 | 1 |
| `wan2.2/Instagirlv2.5-HIGH.safetensors` | 1 | 1 |
| `wan2.2/Instagirlv2.5-LOW.safetensors` | 1 | 1 |
| `FLUX/IC_TRY_ON_v3_e4.safetensors` | 1 | 1 |
| `Flux手部稳定器.safetensors` | 1 | 1 |
| `FLUX/Flux手部稳定器.safetensors` | 1 | 1 |
| `FLUX/绘梦物语_毛线材质艺术设计_温暖编织质感3D玩偶创意造型视觉_“纱线”FLUX1.safetensors` | 1 | 1 |
| `FLUX/Asir毛线风格模型_1.0.safetensors` | 1 | 1 |
| `FLUX/Cartoon flat_卡通扁平画风_v1.0.safetensors` | 1 | 1 |
| `FLUX/AWPortraitCN.safetensors` | 1 | 1 |
| `FLUX/F.1-真实网图氛围_beta.safetensors` | 1 | 1 |
| `FLUX/手绘豆豆眼Flux版_v1.1.safetensors` | 1 | 1 |
| `FLUX/Aziib_Pixel_Style.safetensors` | 1 | 1 |
| `FLUX/多视图F1_一致性与多角度_多视角V1.safetensors` | 1 | 1 |
| `Wan2_1-InfiniTetalk-Single_fp16.safetensors` | 1 | 1 |
| `Wan2_1-HuMo-14B_fp8_e4m3fn_scaled_KJ.safetensors` | 1 | 1 |

## TextEncoder 模型

**存放目录**: `models/text_encoders`

| 模型文件 | 使用次数 | 工作流数 |
|----------|----------|----------|
| `umt5-xxl-enc-bf16.safetensors` | 109 | 79 |
| `t5xxl_fp8_e4m3fn.safetensors` | 102 | 94 |
| `umt5_xxl_fp8_e4m3fn_scaled(Org).safetensors` | 61 | 38 |
| `t5xxl_fp8_e4m3fn_scaled.safetensors` | 17 | 16 |
| `t5xxl_fp16.safetensors` | 12 | 9 |
| `umt5_xxl_fp8_e4m3fn_scaled.safetensors` | 11 | 9 |
| `nf_wan_umt5-xxl_fp8_scaled.safetensors` | 8 | 5 |
| `umt5_xxl_fp16.safetensors` | 1 | 1 |

## VAE 模型

**存放目录**: `models/vae`

| 模型文件 | 使用次数 | 工作流数 |
|----------|----------|----------|
| `wan_2.1_vae.safetensors` | 97 | 66 |
| `Wan2_1_VAE_bf16.safetensors` | 85 | 63 |
| `qwen_image_vae.safetensors` | 48 | 40 |
| `flux2-vae.safetensors` | 7 | 7 |
| `ema_vae_fp16.safetensors` | 6 | 6 |
| `wan2.2_vae.safetensors` | 4 | 2 |
| `We are using quantized weights in this workflow, the original flux 2 repo is ...` | 4 | 4 |
| `wan_alpha_2.1_vae_rgb_channel.safetensors.safetensors` | 2 | 1 |
| `wan_alpha_2.1_vae_alpha_channel.safetensors.safetensors` | 2 | 1 |
| `vae-ft-mse-840000-ema-pruned.safetensors` | 2 | 2 |
| `flux2/flux2-vae.safetensors` | 2 | 2 |
| `Wan2.1_VAE.pth` | 2 | 2 |
| `realvisxlV40_v40LightningBakedvae.safetensors` | 2 | 2 |
| `Chroma final model has been released and is hosted [here](https://huggingface...` | 1 | 1 |
| `[Tutorial](https://docs.comfy.org/tutorials/video/wan/wan2-2-s2v
) 

**diffus...` | 1 | 1 |
| `[Tutorial](https://docs.comfy.org/tutorials/video/wan/wan2_2
) | [教程](https:/...` | 1 | 1 |
| `If you get an error in any of the nodes above make sure the files are in the ...` | 1 | 1 |

## LoRA 模型

**存放目录**: `models/loras`

| 模型文件 | 使用次数 | 工作流数 |
|----------|----------|----------|
| `万相特效lora/（lightx2v）Wan21_I2V_14B_lightx2v_cfg_step_distill_lora_rank64.safete...` | 39 | 15 |
| `万相特效lora/(kij)lightx2v_I2V_14B_480p_cfg_step_distill_rank128_bf16.safetensors` | 28 | 15 |
| `万相特效lora/(Kij)lightx2v_T2V_14B_cfg_step_distill_v2_lora_rank64_bf16.safetensors` | 28 | 11 |
| `万相特效lora/Wan21_T2V_14B_lightx2v_cfg_step_distill_lora_rank32.safetensors` | 21 | 11 |
| `万相特效lora/（Kij）lightx2v_T2V_14B_cfg_step_distill_v2_lora_rank128_bf16.safetensors` | 10 | 4 |
| `Wan2.1_T2V_14B_FusionX_LoRA.safetensors` | 7 | 4 |
| `万相特效lora/WAN2.1_SmartphoneSnapshotPhotoReality_v1_by-AI_Characters.safetensors` | 6 | 3 |
| `lightx2v/wan2.2_i2v_A14b_high_noise_lora_rank64_lightx2v_4step_1022.safetensors` | 6 | 3 |
| `lightx2v/wan2.2_i2v_A14b_low_noise_lora_rank64_lightx2v_4step_1022.safetensors` | 6 | 3 |
| `uso-flux1-dit-lora-v1.safetensors` | 6 | 3 |
| `ltx-2/ltx-2-19b-lora-camera-control-dolly-left.safetensors` | 6 | 3 |
| `Wan2.2-Lightning_I2V-A14B-4steps-lora_LOW_fp16.safetensors` | 5 | 4 |
| `Wan2.2-Lightning_I2V-A14B-4steps-lora_HIGH_fp16.safetensors` | 4 | 3 |
| `ltx-2-19b-lora-camera-control-dolly-left.safetensors` | 4 | 2 |
| `ace++/comfyui_portrait_lora64.safetensors` | 4 | 4 |
| `ltx-2/ltx-2-19b-distilled-lora-384.safetensors` | 4 | 4 |
| `ltx-2/ltx-2-19b-ic-lora-detailer.safetensors` | 4 | 4 |
| `Wan2.2-Lightning_T2V-v1.1-A14B-4steps-lora_HIGH_fp16.safetensors` | 3 | 2 |
| `Wan2.2-Lightning_T2V-v1.1-A14B-4steps-lora_LOW_fp16.safetensors` | 3 | 2 |
| `wan2.2/Wan2.2-T2V-A14B-4steps-lora-250928 - low_noise_model.safetensors` | 3 | 2 |
| `flux/ACE++/万物迁移_subject_lora16.safetensors` | 3 | 3 |
| `WAN加速/lightx2v_T2V_14B_cfg_step_distill_v2_lora_rank64_bf16.safetensors` | 3 | 3 |
| `Wan21_I2V_14B_lightx2v_cfg_step_distill_lora_rank64.safetensors` | 3 | 2 |
| `ace++/comfyui_subject_lora16.safetensors` | 3 | 3 |
| `FLUX/flux1-depth-dev-lora.safetensors` | 3 | 3 |
| `SVI/SVI_v2_PRO_Wan2.2-I2V-A14B_HIGH_lora_rank_128_fp16.safetensors` | 2 | 2 |
| `SVI/SVI_v2_PRO_Wan2.2-I2V-A14B_LOW_lora_rank_128_fp16.safetensors` | 2 | 2 |
| `wan2.2_t2v_lightx2v_4steps_lora_v1.1_high_noise.safetensors` | 2 | 2 |
| `WanAnimate_relight_lora_fp16.safetensors` | 2 | 2 |
| `Wan21_T2V_14B_lightx2v_cfg_step_distill_lora_rank64.safetensors` | 2 | 1 |
| `<details><summary><b>Metadata</b></summary><table border='0' cellpadding='3'>...` | 2 | 1 |
| `Kontext_Loras/aldniki_figure_maker_v01.safetensors` | 2 | 1 |
| `Stable-Video-Infinity/svi-shot_lora_rank_128_fp16.safetensors` | 2 | 1 |
| `lightx2v/wan2.1_t2v_14b_lora_rank64_lightx2v_4step.safetensors` | 2 | 2 |
| `fusionX\Wan2.1_T2V_14B_FusionX_LoRA.safetensors` | 2 | 1 |
| `Kontext_Loras/refcontrol_pose.safetensors` | 2 | 1 |
| `万相特效lora/Wan21_CausVid_14B_T2V_lora_rank32.safetensors` | 2 | 2 |
| `万相特效lora/旋转展示效果（触发词r0t4tion 360 degrees rotation）.safetensors` | 2 | 2 |
| `Kontext_Loras/多风格转换.safetensors` | 2 | 2 |
| `ltx-2-19b-distilled-lora-384.safetensors` | 2 | 2 |
| `客户lora/yangmi-80.safetensors` | 2 | 1 |
| `https://civitai.com/models/989221/illustration-juaner-ghibli-style-2d-illustr...` | 2 | 2 |
| `wan2.2_t2v_lightx2v_4steps_lora_v1.1_low_noise.safetensors` | 1 | 1 |
| `[Tutorial](https://docs.comfy.org/tutorials/video/wan/wan2_2
) | [教程](https:/...` | 1 | 1 |
| `[Tutorial](https://docs.comfy.org/tutorials/image/qwen/qwen-image-edit)


## ...` | 1 | 1 |
| `wan2.2_i2v_lightx2v_4steps_lora_v1_low_noise.safetensors` | 1 | 1 |
| `wan2.2_i2v_lightx2v_4steps_lora_v1_high_noise.safetensors` | 1 | 1 |
| `[Tutorial](https://docs.comfy.org/tutorials/video/wan/wan2_2)


## Model link...` | 1 | 1 |
| `[Tutorial](https://docs.comfy.org/tutorials/video/wan/wan2-2-animate
) 

## M...` | 1 | 1 |
| `[Tutorial](https://docs.comfy.org/tutorials/video/wan/wan2_2
)

## VRAM Usage...` | 1 | 1 |
| `qwen-image-edit-2511-multiple-angles-lora.safetensors` | 1 | 1 |
| `万相特效lora/切蛋糕效果（触发词Video of slicing a portion of Cakify (object) with a knife....` | 1 | 1 |
| `sd15_lora_beta_AnimateLCM.safetensors` | 1 | 1 |
| `SD1.5/lorasmore_details.safetensors` | 1 | 1 |
| `Fast_model/AnimateLCM_sd15_t2v_lora.safetensors` | 1 | 1 |
| `万相特效lora/studio_ghibli_wan14b_t2v_v01.safetensors` | 1 | 1 |
| `万相特效lora/波动拳效果（触发词He is lowering his body with legs wide apart and shooting a...` | 1 | 1 |
| `万相特效lora/dbc.safetensors` | 1 | 1 |
| `UniAnimate-Wan2.1-14B-Lora-12000-fp16.safetensors` | 1 | 1 |
| `万相特效lora/gun_i2v-epoch20-机枪.safetensors` | 1 | 1 |
| `万相特效lora/橡皮泥效果（触发词sq41sh squish effect）.safetensors` | 1 | 1 |
| `万相特效lora/Wan_i2v_hadouken_v2_s1200.safetensors` | 1 | 1 |
| `万相特效lora/wan2.1-1.3b-control-lora-tile-v0.2_comfy.safetensors` | 1 | 1 |
| `lightx2v/Wan2.2-T2V-A14B-4steps-lora-rank64-Seko-V2.0-high_noise_model.safete...` | 1 | 1 |
| `lightx2v/Wan2.2-T2V-A14B-4steps-lora-rank64-Seko-V2.0-low_noise_model.safeten...` | 1 | 1 |
| `flux/ACE++/本地图像编辑_lora16.safetensors` | 1 | 1 |
| `flux/ACE++/人像人物_portrait_lora64.safetensors` | 1 | 1 |
| `flux/ACE++/catvton-flux-lora-alpha.safetensors` | 1 | 1 |
| `Fast_model/Hyper-SD15-8steps-CFG-lora.safetensors` | 1 | 1 |
| `c:\loras\my_lora.safetensors` | 1 | 1 |
| `Kontext_Loras/Kontext-转绘红剪纸风格_k1.0.safetensors` | 1 | 1 |
| `Kontext_Loras/kontext-全自动人像精修_1.0.safetensors` | 1 | 1 |
| `Kontext_Loras/marker04-6-1470.safetensors` | 1 | 1 |
| `Kontext_Loras/sock_remove.safetensors` | 1 | 1 |
| `Kontext_Loras/high_detail.safetensors` | 1 | 1 |
| `Kontext_Loras/ZOEY-kontext-万物法相特效_Alpha.safetensors` | 1 | 1 |
| `Kontext_Loras/Kontext版-拍立得相片_V1.safetensors` | 1 | 1 |
| `Kontext_Loras/_Broccoli-Hair-Kontext-Dev_v1.safetensors` | 1 | 1 |
| `Kontext_Loras/latexClothes_kontext_byJaneB.safetensors` | 1 | 1 |
| `Kontext Loras/HDR360.safetensors` | 1 | 1 |
| `Kontext_Loras/幻象绘影万物国画风格-GuoHuaKontextLoRA.safetensors` | 1 | 1 |
| `Kontext_Loras/人像kontext背景光线融合_v.1.0.safetensors` | 1 | 1 |
| `Kontext_Loras/万物皆盲盒(kontext+f.1)_kontext！丙火.safetensors` | 1 | 1 |
| `Kontext_Loras/幻象绘影HXHY亚洲风格写实-RealisticKontextLoRA1.5.safetensors` | 1 | 1 |
| `Kontext_Loras/clothes_remover_v0.safetensors` | 1 | 1 |
| `Kontext_Loras/ZOEY-kontext角度编辑器_Alpha.safetensors` | 1 | 1 |
| `Kontext_Loras/kontext_hires-25620.safetensors` | 1 | 1 |
| `Kontext_Loras/etching_print_v3-4-850.safetensors` | 1 | 1 |
| `Kontext_Loras/幻象绘影取衣去人-TakeclothesKontextLoRA.safetensors` | 1 | 1 |
| `Kontext_Loras/kontext-turnaround-sheet-v1.safetensors` | 1 | 1 |
| `Kontext_Loras/ZOEY-kontext-电商换背景_Alpha.safetensors` | 1 | 1 |
| `Kontext_Loras/Three-view sketch.safetensors` | 1 | 1 |
| `Kontext_Loras/HDR360.safetensors` | 1 | 1 |
| `Kontext_Loras/kontexe人物摄影打光调色.safetensors` | 1 | 1 |
| `Kontext_Loras/mech-anything-kontext.safetensors` | 1 | 1 |
| `Kontext_Loras/slim_v1.safetensors` | 1 | 1 |
| `## Model links

**Base model**

- Download [flux2_dev_fp8mixed.safetensors](h...` | 1 | 1 |
| `Guide: [Subgraph](https://docs.comfy.org/interface/features/subgraph)

## LTX...` | 1 | 1 |
| `next-scene_lora-v2-3000.safetensors` | 1 | 1 |
| `配套Lora 360全景Lora_360HDR.safetensors` | 1 | 1 |
| `FastWan_T2V_14B_480p_lora_rank_64_bf16.safetensors` | 1 | 1 |
| `Wan21_PusaV1_LoRA_14B_rank512_bf16.safetensors` | 1 | 1 |
| `wan2.2/eddy/lightx2v_14B_T2V_cfg_step_distill_lora_adaptive_rank_quantile_0.1...` | 1 | 1 |
| `flux-lora-SHQ-4.safetensors` | 1 | 1 |
| `FLUX/戒指首饰佩戴 产品展示 Flux1.d Lora_v1.0.safetensors` | 1 | 1 |
| `Checkpoint：
https://civitai.com/models/133005?modelVersionId=357609

StyleAli...` | 1 | 1 |
| `FLUX/flux1-canny-dev-lora.safetensors` | 1 | 1 |
| `FLUX/墨幽-F.1-Lora-网图_MYH-1.1.safetensors` | 1 | 1 |
| `https://huggingface.co/Comfy-Org/flux1-dev/blob/main/flux1-dev-fp8.safetensor...` | 1 | 1 |
| `Z-image/my_first_lora_v1.safetensors` | 1 | 1 |
| `Kijai/Wan_2_1_T2V_14B_480p_rCM_lora_average_rank_83_bf16.safetensors` | 1 | 1 |
| `ltx-2/ltx-2-19b-ic-lora-pose-control.safetensors` | 1 | 1 |

## ControlNet 模型

**存放目录**: `models/controlnet`

| 模型文件 | 使用次数 | 工作流数 |
|----------|----------|----------|
| `SDXL/control_instant_id_sdxl.safetensors` | 11 | 8 |
| `FLUX/FLUX.1-dev-ControlNet-Union-Pro-v2.safetensors` | 8 | 8 |
| `Wan21_Uni3C_controlnet_fp16.safetensors` | 6 | 4 |
| `SD1.5/control_v11p_sd15_openpose_fp16.safetensors` | 4 | 4 |
| `SD1.5/control_v11f1p_sd15_depth_fp16.safetensors` | 3 | 3 |
| `FLUX/FLUX.1-dev-ControlNet-Union-Pro-Shakker-Labs.safetensors` | 3 | 3 |
| `qwen/InstantX_Qwen-lmage-ControlNet-inpaint.safetensors` | 2 | 2 |
| `qwen/InstantX_Qwen-lmage-ControlNet-Union.safetensors` | 2 | 2 |
| `Qwen-Image-ControlNet-Inpainting.safetensors` | 2 | 2 |
| `control_v11p_sd15_canny_fp16.safetensors` | 1 | 1 |
| `SD1.5/control_v11e_sd15_ip2p_fp16.safetensors` | 1 | 1 |
| `SD1.5/control_v11p_sd15_lineart_fp16.safetensors` | 1 | 1 |
| `flux/FLUX.1-dev-ControlNet-Union-Pro.safetensors` | 1 | 1 |
| `Qwen-Image-ControlNet-Union.safetensors` | 1 | 1 |
| `qwen_image_inpaint_diffsynth_controlnet.safetensors` | 1 | 1 |
| `Qwen-Image-InstantX-ControlNet-Union.safetensors` | 1 | 1 |
| `SDXL/深度controlnet-depth-sdxl-1.0.safetensors` | 1 | 1 |
| `FLUX/alimama/FLUX.1-dev-Controlnet-Inpainting-Beta.safetensors` | 1 | 1 |
| `TTPLANET_Controlnet_Tile_realistic_v2_fp16.safetensors` | 1 | 1 |
| `TTPLANET_Controlnet_Tile_realistic_v1_fp16.safetensors` | 1 | 1 |
| `SD1.5/control_v11f1e_sd15_tile_fp16.safetensors` | 1 | 1 |
| `flux-depth-controlnet-v3.safetensors` | 1 | 1 |
| `SDXL\xinsir\controlnet-openpose-sdxl-1.0.safetensors` | 1 | 1 |

## CLIP 模型

**存放目录**: `models/clip`

| 模型文件 | 使用次数 | 工作流数 |
|----------|----------|----------|
| `clip_l.safetensors` | 126 | 112 |

## CLIP_Vision 模型

**存放目录**: `models/clip_vision`

| 模型文件 | 使用次数 | 工作流数 |
|----------|----------|----------|
| `sigclip_vision_patch14_384.safetensors` | 34 | 30 |
| `clip_vision_vit_h.safetensors` | 27 | 20 |
| `clip_vision_h.safetensors` | 23 | 18 |
| `open-clip-xlm-roberta-large-vit-huge-14_fp16.safetensors` | 13 | 11 |
| `CLIP-ViT-H-14-laion2B-s32B-b79K.safetensors` | 8 | 4 |

## Upscaler 模型

**存放目录**: `models/upscale_models`

| 模型文件 | 使用次数 | 工作流数 |
|----------|----------|----------|
| `2xNomosUni_esrgan_multijpg.pth` | 17 | 13 |
| `ltx-2-spatial-upscaler-x2-1.0.safetensors` | 6 | 6 |
| `2xNomosUni_esrgan_multijpg.safetensors` | 1 | 1 |
| `Qwen/qwen_image_edit_2511_upscale.safetensors` | 1 | 1 |

## Redux 模型

**存放目录**: `models/style_models`

| 模型文件 | 使用次数 | 工作流数 |
|----------|----------|----------|
| `flux1-redux-dev.safetensors` | 24 | 24 |
| `FLUX.1-Redux-dev.safetensors` | 3 | 3 |

## Other 模型

**存放目录**: `models/`

| 模型文件 | 使用次数 | 工作流数 |
|----------|----------|----------|
| `dw-ll_ucoco_384_bs5.torchscript.pt` | 28 | 19 |
| `yolox_l.torchscript.pt` | 14 | 10 |
| `ltx-2/ltx-2-19b-dev-fp8.safetensors` | 12 | 4 |
| `InstantID_ip-adapter.bin` | 11 | 8 |
| `ae.safetensors` | 10 | 10 |
| `4x_NMKD-Siax_200k.pth` | 9 | 6 |
| `4K yangmi.safetensors` | 9 | 3 |
| `depth_anything_v2_vitl.pth` | 9 | 9 |
| `ltx-2-19b-dev-fp8.safetensors` | 8 | 3 |
| `dreamshaperXL_v21TurboDPMSDE.safetensors` | 7 | 5 |
| `seedvr2_ema_3b_fp8_e4m3fn.safetensors` | 7 | 7 |
| `LEOSAM HelloWorld 新世界 SDXL大模型_v6.0.safetensors` | 7 | 3 |
| `bbox/face_yolov8m.pt` | 7 | 5 |
| `gemma_3_12B_it_fp8_e4m3fn.safetensors` | 6 | 6 |
| `sam2_hiera_base_plus.safetensors` | 5 | 3 |
| `ltx-2-19b-distilled.safetensors` | 5 | 2 |
| `4x-UltraSharp.pth` | 5 | 5 |
| `z_image_turbo_bf16.safetensors` | 5 | 5 |
| `wav2vec2_large_english_fp16.safetensors` | 4 | 2 |
| `4xNomos8kDAT.safetensors` | 4 | 3 |
| `rife47.pth` | 4 | 4 |
| `depth_anything_vitl14.pth` | 4 | 4 |
| `face_yolov8m.pt` | 4 | 3 |
| `ip-adapter_pulid_sdxl_fp16.safetensors` | 4 | 3 |
| `ViT-L-14-TEXT-detail-improved-hiT-GmP-HF.safetensors` | 4 | 4 |
| `SDXL/xinsir_union_promax.safetensors` | 4 | 3 |
| `4x-ClearRealityV1_Soft.pth` | 3 | 2 |
| `sam2_hiera_large.safetensors` | 3 | 3 |
| `SDXL/xinsir_canny_v2.safetensors` | 3 | 2 |
| `motionModel_v01.ckpt` | 3 | 1 |
| `fill_onereward_fp8.safetensors` | 3 | 3 |
| `rife49.pth` | 3 | 3 |
| `SDXL/RealVisXL_V4.0.safetensors` | 3 | 3 |
| `SD1.5/majicMIX-realistic-麦橘写实-v7.safetensors` | 3 | 2 |
| `sam_vit_h_4b8939.pth` | 3 | 3 |
| `SDXL/mistoLine_rank256.safetensors` | 3 | 2 |
| `Lynx/lynx_lite_resampler_fp32.safetensors` | 2 | 1 |
| `ditto/ditto_global_comfy.safetensors` | 2 | 1 |
| `epoch-13-1500_changed.safetensors` | 2 | 1 |
| `WVVtJFD90b8SsU6EzeGkO_adapter_model_comfy.safetensors` | 2 | 1 |
| `depth_anything_v2_vitl_fp16.safetensors` | 2 | 1 |
| `float.pth` | 2 | 2 |
| `fantasytalking_fp16.safetensors` | 2 | 2 |
| `sam2.1_hiera_base_plus.safetensors` | 2 | 2 |
| `unet_fp8.safetensors` | 2 | 1 |
| `OmniSR_X2_DIV2K.safetensors` | 2 | 2 |
| `SD1.5/Realistic Vision_V6.0 B1.safetensors` | 2 | 2 |
| `gemma_3_12B_it.safetensors` | 2 | 2 |
| `功能模型（生图勿用）/SUPIR/SUPIR-v0Q_fp16.safetensors` | 2 | 2 |
| `fooocus_inpaint_head.pth` | 2 | 2 |
| `Juggernaut_X_RunDiffusion.safetensors` | 2 | 2 |
| `sam_vit_b_01ec64.pth` | 2 | 2 |
| `SDXL/CN-anytest_v4-marged.safetensors` | 2 | 1 |
| `dreamShaper_8.safetensors` | 2 | 2 |
| `ip-adapter-plus_sdxl_vit-h.safetensors` | 2 | 1 |
| `Chroma1-HD-fp8_scaled_rev2.safetensors` | 1 | 1 |
| `lightx2v_I2V_14B_480p_cfg_step_distill_rank64_bf16.safetensors` | 1 | 1 |
| `awpainting_v13.safetensors` | 1 | 1 |
| `AnimateDiff/v3_sd15_sparsectrl_rgb.ckpt` | 1 | 1 |
| `AWPainting_v1.5.safetensors` | 1 | 1 |
| `low_noise_model.safetensors` | 1 | 1 |
| `high_noise_model.safetensors` | 1 | 1 |
| `Formidable (Azur Lane) Swimsuit 可畏 泳装_V1-04.safetensors` | 1 | 1 |
| `mm_sd_v15_v2.ckpt` | 1 | 1 |
| `SD1.5/revAnimated_v2Pruned.safetensors` | 1 | 1 |
| `GFPGANv1.4.pth` | 1 | 1 |
| `svd_xt_1_1.safetensors` | 1 | 1 |
| `unet.pth` | 1 | 1 |
| `seedvr2_ema_7b_fp16.safetensors` | 1 | 1 |
| `lightx2v_I2V_14B_480p_cfg_step_distill_rank128_bf16.safetensors` | 1 | 1 |
| `pcm_sd15_smallcfg_2step_converted.safetensors` | 1 | 1 |
| `depth_anything_v2_vits.pth` | 1 | 1 |
| `.safetensors` | 1 | 1 |
| `kontext\clothes_remover_v0.safetensors` | 1 | 1 |
| `MelBandRoFormer_comfy/MelBandRoformer_fp32.safetensors` | 1 | 1 |
| `8x_NMKD-Superscale_150000_G.pth` | 1 | 1 |
| `室内装修设计效果图大模型_1.0.safetensors` | 1 | 1 |
| `depth_anything_v2_vitb_fp16.safetensors` | 1 | 1 |
| `depth_anything_v2_vitb.pth` | 1 | 1 |
| `sam2.1_hiera_large.safetensors` | 1 | 1 |
| `4xFFHQDAT.safetensors` | 1 | 1 |
| `big-lama.pt` | 1 | 1 |
| `codeformer.pth` | 1 | 1 |
| `SDXL/xinsir_openpose_twins.safetensors` | 1 | 1 |
| `bustyFC-2.1.safetensors` | 1 | 1 |
| `SDXL/比鲁斯建筑景观室内大模型_0.40B_PRO.safetensors` | 1 | 1 |
| `SDXL/毛线材质海报创意_KV_电商产品造物设计 _ 万物毛线_v1 beta.safetensors` | 1 | 1 |
| `IC-Light/iclight_sd15_fc.safetensors` | 1 | 1 |
| `SDXL/OpenPoseXL2.safetensors` | 1 | 1 |
| `SDXL/sdxl_silders/professional.pt` | 1 | 1 |
| `SDXL/sdxl_silders/PE_PencilDrawing.safetensors` | 1 | 1 |
| `depth_anything_v2_vitl_fp32.safetensors` | 1 | 1 |
| `选择tile高清放大模型，推荐
RealitiesEdgeXLLIGHTNING_TURBOV7.safetensors` | 1 | 1 |
| `SUPIR\SUPIR-v0Q_fp16.safetensors` | 1 | 1 |
| `leosamsHelloworldSDXL_helloworldSDXL32DPO.safetensors` | 1 | 1 |
| `SDXL/全息光效_SDXL_v1.0.safetensors` | 1 | 1 |
| `bbox/hand_yolov8s.pt` | 1 | 1 |
| `SDXL/sdxl_silders/fix_hands.pt` | 1 | 1 |
| `segmentation_XL/diffusion_pytorch_model.safetensors` | 1 | 1 |
| `LBM/model.safetensors` | 1 | 1 |
| `SDXL/leosamsHelloworldSDXL_helloworldSDXL32DPO.safetensors` | 1 | 1 |
| `AWPortraitCN.safetensors` | 1 | 1 |
| `SDXL/aamXLAnimeMix_v10.safetensors` | 1 | 1 |
| `SDXL/araminta_k_midsommar_cartoon.safetensors` | 1 | 1 |
| `ip-adapter-plus_sd15.safetensors` | 1 | 1 |
| `segmentation_1.5/diffusion_pytorch_model.safetensors` | 1 | 1 |
| `1x-ITF-SkinDiffDetail-Lite-v1.pth` | 1 | 1 |
| `infinitetalk_multi.safetensors` | 1 | 1 |
| `whisper_large_v3_encoder_fp16.safetensors` | 1 | 1 |

---

## 模型下载说明

### 目录结构

```
ComfyUI/
└── models/
    ├── diffusion_models/    # 扩散模型 (Wan, Flux, Qwen 等)
    ├── text_encoders/       # 文本编码器 (T5, UMT5, CLIP 等)
    ├── vae/                 # VAE 模型
    ├── loras/               # LoRA 模型
    ├── controlnet/          # ControlNet 模型
    ├── clip/                # CLIP 文本模型
    ├── clip_vision/         # CLIP 视觉模型
    ├── ipadapter/           # IPAdapter 模型
    ├── upscale_models/      # 放大模型
    ├── style_models/        # 风格模型 (Redux 等)
    └── checkpoints/         # 完整检查点模型
```

### 常用模型下载源

1. **HuggingFace**: https://huggingface.co/
2. **Civitai**: https://civitai.com/
3. **ModelScope (国内)**: https://modelscope.cn/

### 代理设置 (中国服务器)

下载国外模型时需要开启代理：

```bash
proxy-on    # 启用代理
# 下载模型...
proxy-off   # 关闭代理
```

---

**生成时间**: 2025-01-25
**工作流数量**: 494
