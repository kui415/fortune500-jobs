import json
import urllib.request
from datetime import datetime, timezone, timedelta

# 第一批目标外企（均为官网标准 Workday 接口）
COMPANIES = [
    {
        "id": "nvidia",
        "name": "英伟达 (NVIDIA)",
        "tag": "芯片 / AI",
        "api": "https://nvidia.wd5.myworkdayjobs.com/wday/cxs/nvidia/NVIDIAExternalCareerSite/jobs",
        "base_url": "https://nvidia.wd5.myworkdayjobs.com/NVIDIAExternalCareerSite"
    },
    {
        "id": "intel",
        "name": "英特尔 (Intel)",
        "tag": "芯片 / 系统软件",
        "api": "https://intel.wd1.myworkdayjobs.com/wday/cxs/intel/External/jobs",
        "base_url": "https://intel.wd1.myworkdayjobs.com/External"
    },
    {
        "id": "qualcomm",
        "name": "高通 (Qualcomm)",
        "tag": "通信 / 嵌入式",
        "api": "https://qualcomm.wd12.myworkdayjobs.com/wday/cxs/qualcomm/External/jobs",
        "base_url": "https://qualcomm.wd12.myworkdayjobs.com/External"
    },
    {
        "id": "broadcom",
        "name": "博通 (Broadcom)",
        "tag": "半导体 / 企业软件",
        "api": "https://broadcom.wd1.myworkdayjobs.com/wday/cxs/broadcom/External_Career/jobs",
        "base_url": "https://broadcom.wd1.myworkdayjobs.com/External_Career"
    },
    {
        "id": "rockwell",
        "name": "罗克韦尔自动化 (Rockwell)",
        "tag": "工业自动化",
        "api": "https://rockwellautomation.wd1.myworkdayjobs.com/wday/cxs/rockwellautomation/External_Rockwell_Automation/jobs",
        "base_url": "https://rockwellautomation.wd1.myworkdayjobs.com/External_Rockwell_Automation"
    }
]

def fetch_workday_jobs(company, max_pages=2):
    jobs = []
    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    }
    for page in range(max_pages):
        payload = json.dumps({
            "appliedFacets": {},
            "limit": 20,
            "offset": page * 20,
            "searchText": "China"
        }).encode("utf-8")
        
        req = urllib.request.Request(company["api"], data=payload, headers=headers, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                postings = data.get("jobPostings", [])
                if not postings:
                    break
                for item in postings:
                    ext_path = item.get("externalPath", "")
                    jobs.append({
                        "title": item.get("title", "未命名岗位"),
                        "location": item.get("locationsText", "未知地点"),
                        "posted": item.get("postedOn", ""),
                        "url": company["base_url"] + ext_path
                    })
        except Exception as e:
            print(f"[{company['name']}] 第 {page+1} 页抓取失败: {e}")
            break
    return jobs

def main():
    beijing_tz = timezone(timedelta(hours=8))
    result = {
        "updated_at": datetime.now(beijing_tz).strftime("%Y-%m-%d %H:%M (北京时间)"),
        "companies": []
    }
    
    for comp in COMPANIES:
        print(f"正在抓取: {comp['name']} ...")
        jobs = fetch_workday_jobs(comp)
        print(f" -> 获取到 {len(jobs)} 条岗位")
        result["companies"].append({
            "id": comp["id"],
            "name": comp["name"],
            "tag": comp["tag"],
            "career_home": comp["base_url"],
            "jobs": jobs
        })
        
    with open("jobs.json", "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    print("全部抓取完成，已保存到 jobs.json")

if __name__ == "__main__":
    main()
