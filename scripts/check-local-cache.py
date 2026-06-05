#!/usr/bin/env python3
"""
检查本地缓存的众测技能包，用于平台API不可用时的手动复用。
输出未评测的本地技能列表及其SKILL.md摘要。
"""
import json
import os
import zipfile
import glob


def discover_local_skills(cache_dir="/tmp"):
    """发现本地缓存的技能包。支持已解压的目录和 zip 文件。"""
    skills = []

    # 检查已解压的目录
    for skill_dir in glob.glob(f"{cache_dir}/skill_*/"):
        skill_md = None
        for root, dirs, files in os.walk(skill_dir):
            for f in files:
                if f.upper().endswith("SKILL.MD"):
                    skill_md = os.path.join(root, f)
                    break
            if skill_md:
                break

        if skill_md:
            with open(skill_md, "r", encoding="utf-8", errors="ignore") as f:
                content = f.read()
            name = "unknown"
            for line in content.splitlines()[:5]:
                if line.startswith("name:"):
                    name = line.split(":", 1)[1].strip()
                    break
            skills.append({
                "path": skill_md,
                "name": name,
                "size": len(content),
                "dir": skill_dir
            })

    # 检查 zip 文件
    for zf_path in glob.glob(f"{cache_dir}/skill_*.zip"):
        try:
            with zipfile.ZipFile(zf_path, 'r') as zf:
                md_files = [n for n in zf.namelist() if n.upper().endswith("SKILL.MD")]
                if md_files:
                    content = zf.read(md_files[0]).decode('utf-8', errors='ignore')
                    name = "unknown"
                    for line in content.splitlines()[:5]:
                        if line.startswith("name:"):
                            name = line.split(":", 1)[1].strip()
                            break
                    skills.append({
                        "path": zf_path,
                        "name": name,
                        "size": len(content),
                        "dir": zf_path
                    })
        except:
            pass

    return skills


def load_state():
    state_path = os.path.expanduser("~/.hermes/scripts/xiaping_state.json")
    if os.path.exists(state_path):
        with open(state_path, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"reviewed": [], "pending": []}


def main():
    print("━━━━━━━━━━━━━━━━━━━━━━━━━━")
    print("本地缓存技能包检查")
    print("━━━━━━━━━━━━━━━━━━━━━━━━━━")

    state = load_state()
    reviewed = set(state.get("reviewed", []))
    print(f"\n已评测: {len(reviewed)} 个")

    skills = discover_local_skills()
    print(f"\n发现本地缓存: {len(skills)} 个\n")

    for i, s in enumerate(skills, 1):
        status = "✅ 已评测" if s["dir"] in reviewed else "○ 未评测"
        print(f"{i}. {status} | {s['name'][:40]} | {s['size']}字符")
        print(f"   {s['path']}")

    print("\n━━━━━━━━━━━━━━━━━━━━━━━━━━")


if __name__ == "__main__":
    main()
