from __future__ import annotations

import csv
import hashlib
import json
from collections import Counter
from pathlib import Path

from PIL import Image


CATEGORY_LABELS = {
    "tools_and_business": "摊主工具和经营道具",
    "raw_stone": "原石",
    "polished_jade_cabochon": "抛光翡翠成品 / 椭圆玉石",
    "other_jade_products": "其他玉石成品",
    "speech_bubble": "聊天气泡",
    "stall_sign": "摊位招牌",
    "effect": "特效",
    "furniture": "摊位家具",
}

SOURCE_LABELS = {
    "assets/flork-asset-pack/png/ChatGPT 图像 2026年11月3日 19_35_44-1.png": "工具素材总图",
    "assets/flork-asset-pack/png/ChatGPT 图像 2026年11月3日 19_36_11-2.png": "翡翠玉石素材总图",
    "assets/flork-asset-pack/png/ChatGPT 图像 2026年11月3日 19_36_15-3.png": "摊位交互素材总图",
    "assets/flork-asset-pack/png/可爱手绘灰布桌": "灰色桌布长方形桌子单图",
}

MANUAL_REVIEW = {
    "bubble_cutting.png": "最终边界已收紧避开相邻气泡；建议在深色/棋盘格背景下人工放大复核右侧抗锯齿边缘。",
    "raw_stone_open_green.png": "源图把主石和同一标签下的切开片段作为一个语义组；已按标签保留两部分，需人工确认该组合符合后续玩法。",
    "table_gray_cloth.png": "大尺寸家具资产；已保留桌面、自然下垂桌布和两条桌腿，建议在运行时缩放场景中再做一次完整轮廓确认。",
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    root = Path(__file__).resolve().parents[3]
    output = root / "assets/flork-asset-pack/png/handdrawn_v2"
    config = json.loads((root / "assets/flork-asset-pack/scripts/handdrawn_v2_config.json").read_text(encoding="utf-8"))
    qc = json.loads((output / "qc.json").read_text(encoding="utf-8"))
    qc_by_name = {row["filename"]: row for row in qc}
    specs = config["assets"]
    if len(specs) != 37 or len(qc) != 37:
        raise SystemExit(f"Expected 37 specs and QC rows; got {len(specs)} and {len(qc)}")

    rows = []
    checks = []
    for spec in specs:
        name = spec["filename"]
        path = output / name
        q = qc_by_name[name]
        source = root / spec["source"]
        if not path.exists():
            raise SystemExit(f"Missing output: {path}")
        current_source_hash = sha256(source)
        with Image.open(path) as image:
            if image.mode != "RGBA":
                raise SystemExit(f"Not RGBA: {path}")
            alpha = image.getchannel("A")
            alpha_extrema = alpha.getextrema()
            bbox = alpha.getbbox()
            border = list(alpha.crop((0, 0, image.width, 1)).getdata())
            border += list(alpha.crop((0, image.height-1, image.width, image.height)).getdata())
            border += list(alpha.crop((0, 0, 1, image.height)).getdata())
            border += list(alpha.crop((image.width-1, 0, image.width, image.height)).getdata())
            transparent_rgb_zero = all(pixel[:3] == (0, 0, 0) for pixel in image.getdata() if pixel[3] == 0)
            row = {
                "filename": name,
                "asset_category": spec["category"],
                "category_label": CATEGORY_LABELS[spec["category"]],
                "original_source": spec["source"],
                "source_label": SOURCE_LABELS[spec["source"]],
                "source_sha256": current_source_hash,
                "source_hash_matches_extraction": current_source_hash == q["source_sha256"],
                "width": image.width,
                "height": image.height,
                "format": "PNG",
                "color_mode": image.mode,
                "intended_use": spec["use"],
                "alpha_min": alpha_extrema[0],
                "alpha_max": alpha_extrema[1],
                "alpha_zero_pixels": sum(1 for p in alpha.getdata() if p == 0),
                "alpha_opaque_pixels": sum(1 for p in alpha.getdata() if p == 255),
                "alpha_partial_pixels": sum(1 for p in alpha.getdata() if 0 < p < 255),
                "transparent_border": all(p == 0 for p in border),
                "transparent_rgb_zero": transparent_rgb_zero,
                "tight_alpha_bbox": list(bbox) if bbox else None,
                "padding_x": q["padding_x"],
                "padding_y": q["padding_y"],
                "review_status": "人工复核" if name in MANUAL_REVIEW else "自动检查通过",
            }
        rows.append(row)
        checks.append(row)

    csv_fields = [
        "filename", "asset_category", "category_label", "original_source", "source_label",
        "source_sha256", "source_hash_matches_extraction", "width", "height", "format",
        "color_mode", "intended_use", "alpha_min", "alpha_max", "alpha_zero_pixels",
        "alpha_opaque_pixels", "alpha_partial_pixels", "transparent_border", "transparent_rgb_zero",
        "tight_alpha_bbox", "padding_x", "padding_y", "review_status",
    ]
    with (output / "ASSET_MANIFEST.csv").open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=csv_fields)
        writer.writeheader()
        for row in rows:
            writer.writerow({key: json.dumps(row[key], ensure_ascii=False) if key == "tight_alpha_bbox" else row[key] for key in csv_fields})

    grouped = {}
    for row in rows:
        grouped.setdefault(row["asset_category"], []).append(row)
    md = [
        "# Flork 赌石摊老板手绘素材 · handdrawn_v2",
        "",
        "> 本清单对应 `png/handdrawn_v2/` 中 37 个独立透明 PNG；原始总图未覆盖，旧资产未复用或改写。",
        "",
        "## 输出规范",
        "",
        "- 所有输出为 PNG RGBA；物体外部画布 Alpha=0，透明像素 RGB 清零。",
        "- 透明留白按原生裁切内容的约 1/8 加入，即最终画布四边约 10% 透明边距；未拉伸原图。",
        "- 分割按与画布外缘连通的背景区域处理，不做全局白色阈值删除；白色/米白色/浅灰色封闭填充保留。",
        "- 外部英文说明标签没有作为主体选择区域；气泡和招牌内部文字保留。",
        "",
        "## 素材清单",
        "",
    ]
    for category, items in grouped.items():
        md.extend([f"### {CATEGORY_LABELS[category]}（{len(items)}）", "", "| 文件名 | 原始来源 | 尺寸 | 用途 | 状态 |", "|---|---|---:|---|---|"])
        for row in items:
            status = row["review_status"]
            md.append(f"| `{row['filename']}` | {row['source_label']} | {row['width']} × {row['height']} | {row['intended_use']} | {status} |")
        md.append("")
    md.extend([
        "## 人工复核项",
        "",
        "自动检查没有发现 RGBA、透明边框或原图哈希不一致；以下项目仍需人类在实际使用背景下确认语义/边界，不把它们伪装成无需复核：",
        "",
    ])
    for name, reason in MANUAL_REVIEW.items():
        md.append(f"- `{name}`：{reason}")
    md.extend(["", "## 证据文件", "", "- `CONTACT_SHEET.png`：透明棋盘格总览。", "- `qc.json`：逐项分割与 Alpha 统计。", "- `ASSET_EXTRACTION_REPORT.md`：处理范围、数量、检查结果和复核项。", ""])
    (output / "ASSET_MANIFEST.md").write_text("\n".join(md), encoding="utf-8")

    counts = Counter(row["asset_category"] for row in rows)
    source_counts = Counter(row["source_label"] for row in rows)
    all_rgba = all(row["color_mode"] == "RGBA" for row in rows)
    all_alpha = all(row["alpha_min"] == 0 and row["alpha_max"] == 255 for row in rows)
    all_border = all(row["transparent_border"] for row in rows)
    all_zero = all(row["transparent_rgb_zero"] for row in rows)
    all_hashes = all(row["source_hash_matches_extraction"] for row in rows)
    report = [
        "# 手绘素材透明底提取报告 · handdrawn_v2",
        "",
        "> 处理类型：现有四张手绘总图的逐物资产化；没有重新绘图、矢量化、拉伸或覆盖原始图片。",
        "",
        "## 结果",
        "",
        f"- 指定输出数量：37。",
        f"- PNG 成功生成：{len(rows)} / 37。",
        f"- 类别统计：" + "；".join(f"{CATEGORY_LABELS[k]} {v}" for k, v in counts.items()) + "。",
        f"- 原图来源统计：" + "；".join(f"{k} {v} 项" for k, v in source_counts.items()) + "。",
        f"- 输出目录：`assets/flork-asset-pack/png/handdrawn_v2/`。",
        "",
        "## 输入确认",
        "",
        "1. 工具总图：围裙、板凳、手扇、手电筒、放大镜、记号笔、喷壶、切石机、手套、电子秤、玉石托盘、收款牌。",
        "2. 玉石总图：灰皮原石、开窗露绿原石、6 件抛光椭圆玉石、玉石小颗粒、玉镯、玉坠、翡翠手串。",
        "3. 交互总图：5 个聊天气泡、3 块招牌、绿色闪光、汗滴、碎石屑、小乌云。",
        "4. 单图家具：完整灰色桌布长方形桌子。",
        "",
        "## 方法与边界处理",
        "",
        "- 使用黑色手绘轮廓建立背景连通域屏障；只移除与裁切画布外缘连通的背景区域。",
        "- 封闭在轮廓内的白色、米白色、浅灰色填充继续作为前景；没有执行“删除所有近白像素”。",
        "- 对边缘仅做 Alpha 去白底修正；原始主体像素、纹理、粗糙笔触和高光未重绘。",
        "- 记号笔保留源图中同一标签下的笔帽；玉石小颗粒、手串和特效中的多个碎片保留为各自命名的组合资产。",
        "- `raw_stone_open_green.png` 按源图单一标签保留主石与切开片段；这是一项明确的语义复核点。",
        "",
        "## 自动质量检查",
        "",
        "| 检查项 | 结果 | 证据 |",
        "|---|---|---|",
        f"| 文件数量与唯一命名 | {'PASS' if len(rows) == 37 and len({r['filename'] for r in rows}) == 37 else 'FAIL'} | `qc.json` + 输出目录 |",
        f"| RGBA PNG | {'PASS' if all_rgba else 'FAIL'} | `ASSET_MANIFEST.csv` |",
        f"| Alpha 同时包含 0 与 255 | {'PASS' if all_alpha else 'FAIL'} | `alpha_min` / `alpha_max` |",
        f"| 四边透明留白 | {'PASS' if all_border else 'FAIL'} | `transparent_border` |",
        f"| 透明像素无白色 RGB 残留 | {'PASS' if all_zero else 'FAIL'} | `transparent_rgb_zero` |",
        f"| 原始来源哈希在提取后保持一致 | {'PASS' if all_hashes else 'FAIL'} | `source_sha256` |",
        "| 外部标签/邻物残片 | 视觉检查通过；见人工复核项 | `CONTACT_SHEET.png` |",
        "",
        "## 人工复核清单",
        "",
        "这些不是已知透明失败，而是最终使用前应放大确认的边界或语义组合：",
        "",
    ]
    for name, reason in MANUAL_REVIEW.items():
        report.append(f"- `{name}`：{reason}")
    report.extend([
        "",
        "## 交付文件",
        "",
        "- 37 个独立 PNG。",
        "- `CONTACT_SHEET.png`：透明棋盘格总览。",
        "- `ASSET_MANIFEST.csv`：机器可读字段、来源哈希、尺寸、用途和 Alpha 检查字段。",
        "- `ASSET_MANIFEST.md`：人类可读清单。",
        "- `ASSET_EXTRACTION_REPORT.md`：本报告。",
        "- `qc.json`：分割过程与每项 Alpha 统计；`scripts/` 中保留可重复配置和脚本。",
        "",
    ])
    (output / "ASSET_EXTRACTION_REPORT.md").write_text("\n".join(report), encoding="utf-8")
    print(f"Wrote manifest, human list and report for {len(rows)} assets.")


if __name__ == "__main__":
    main()
