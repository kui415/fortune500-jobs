import json
import urllib.request
import urllib.parse
from datetime import datetime, timezone, timedelta

HEADERS = {
    "Content-Type": "application/json",
    "Accept": "application/json",
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
}

# 1. Workday 接口公司（芯片/半导体主力）
WORKDAY_COMPANIES = [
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
    }
]

# 2. 暂做官网直达的公司（后续可按需逐个适配爬虫）
DIRECT_LINK_COMPANIES = [
    {"id": "honeywell", "name": "霍尼韦尔 (Honeywell)", "tag": "工业自动化", "career_home": "https://careers.honeywell.com/us/en/search-results?keywords=China"},
    {"id": "schneider", "name": "施耐德电气 (Schneider)", "tag": "工业自动化", "career_home": "https://careers.se.com/global/jobs?location=China"},
    {"id": "mitsubishi", "name": "三菱电机 (Mitsubishi)", "tag": "工业自动化", "career_home": "https://www.mitsubishielectric.com.cn/"},
    {"id": "apple", "name": "苹果 (Apple)", "tag": "消费电子 / 硬件", "career_home": "https://jobs.apple.com/zh-cn/search?location=china-CHNC"},
    {"id": "sap", "name": "思爱普 (SAP)", "tag": "企业软件 / 工业云", "career_home": "https://jobs.sap.com/search/?q=&locationsearch=China"},
    {"id": "cisco", "name": "思科 (Cisco)", "tag": "网络 / 云原生", "career_home": "https://jobs.cisco.com/jobs/SearchJobs/?21178=%5B207928%5D"},
    {"id": "oracle", "name": "甲骨文 (Oracle)", "tag": "数据库 / 云服务", "career_home": "https://eeho.fa.us2.oraclecloud.com/hcmUI/CandidateExperience/en/sites/jobsearch/requisitions?location=China"},
    {"id": "ibm", "name": "IBM", "tag": "企业云 / AI", "career_home": "https://www.ibm.com/careers/search?field_keyword_05[0]=China"}
]

def fetch_workday(company, max_pages=2):
    jobs = []
    for page in range(max_pages):
        payload = json.dumps({
            "appliedFacets": {},
            "limit": 20,
            "offset": page * 20,
            "searchText": "China"
        }).encode("utf-8")
        req = urllib.request.Request(company["api"], data=payload, headers=HEADERS, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                postings = data.get("jobPostings", [])
                if not postings:
                    break
                for item in postings:
                    jobs.append({
                        "title": item.get("title", "未命名岗位"),
                        "location": item.get("locationsText", "China"),
                        "posted": item.get("postedOn", ""),
                        "url": company["base_url"] + item.get("externalPath", "")
                    })
        except Exception as e:
            print(f"[{company['name']}] 抓取失败: {e}")
            break
    return jobs

def fetch_bosch():
    jobs = []
    url = "https://api.smartrecruiters.com/v1/companies/BoschGroup/postings?q=China&limit=40"
    req = urllib.request.Request(url, headers={"User-Agent": HEADERS["User-Agent"]})
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            for item in data.get("content", []):
                loc = item.get("location", {})
                city = loc.get("city", "")
                country = loc.get("country", "")
                jobs.append({
                    "title": item.get("name", "未命名岗位"),
                    "location": f"{city}, {country}".strip(", ") or "China",
                    "posted": (item.get("releasedDate") or "")[:10],
                    "url": f"https://jobs.smartrecruiters.com/BoschGroup/{item.get('id', '')}"
                })
    except Exception as e:
        print(f"[博世] 抓取失败: {e}")
    return jobs

def fetch_microsoft():
    jobs = []
    url = "https://gcsservices.careers.microsoft.com/search/api/v1/search?l=en_us&pg=1&pgSz=40&o=Relevance&flt=true&lc=China"
    req = urllib.request.Request(url, headers={"User-Agent": HEADERS["User-Agent"]})
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            items = data.get("operationResult", {}).get("result", {}).get("jobs", [])
            for item in items:
                props = item.get("properties", {})
                jobs.append({
                    "title": item.get("title", "未命名岗位"),
                    "location": props.get("primaryLocation", "China"),
                    "posted": (item.get("postingDate") or "")[:10],
                    "url": f"https://jobs.careers.microsoft.com/global/en/job/{item.get('jobId', '')}"
                })
    except Exception as e:
        print(f"[微软] 抓取失败: {e}")
    return jobs

def fetch_amazon():
    jobs = []
    url = "https://www.amazon.jobs/en/search.json?country=CHN&result_limit=40&sort=recent"
    req = urllib.request.Request(url, headers={"User-Agent": HEADERS["User-Agent"]})
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            for item in data.get("jobs", []):
                jobs.append({
                    "title": item.get("title", "未命名岗位"),
                    "location": item.get("normalized_location", "China"),
                    "posted": item.get("posted_date", ""),
                    "url": "https://www.amazon.jobs" + item.get("job_path", "")
                })
    except Exception as e:
        print(f"[亚马逊] 抓取失败: {e}")
    return jobs

def main():
    beijing_tz = timezone(timedelta(hours=8))
    companies_data = []

    # 赛道一：工业自动化（实时抓取）
    print("正在抓取: 博世 (Bosch) ...")
    companies_data.append({
        "id": "bosch",
        "name": "博世 (Bosch)",
        "tag": "工业自动化",
        "career_home": "https://jobs.smartrecruiters.com/BoschGroup?search=China",
        "jobs": fetch_bosch()
    })

    # 赛道二：芯片与半导体（实时抓取）
    for comp in WORKDAY_COMPANIES:
        print(f"正在抓取: {comp['name']} ...")
        companies_data.append({
            "id": comp["id"],
            "name": comp["name"],
            "tag": comp["tag"],
            "career_home": comp["base_url"],
            "jobs": fetch_workday(comp)
        })

    # 赛道三：软件与云计算（实时抓取）
    print("正在抓取: 微软 (Microsoft) ...")
    companies_data.append({
        "id": "microsoft",
        "name": "微软 (Microsoft)",
        "tag": "软件 / 云计算",
        "career_home": "https://jobs.careers.microsoft.com/global/en/search?lc=China",
        "jobs": fetch_microsoft()
    })

    print("正在抓取: 亚马逊 (Amazon) ...")
    companies_data.append({
        "id": "amazon",
        "name": "亚马逊 (Amazon)",
        "tag": "云计算 / AI",
        "career_home": "https://www.amazon.jobs/en/locations/china",
        "jobs": fetch_amazon()
    })

    # 其余 8 家（官网直达入口）
    for comp in DIRECT_LINK_COMPANIES:
        companies_data.append({
            "id": comp["id"],
            "name": comp["name"],
            "tag": comp["tag"],
            "career_home": comp["career_home"],
            "jobs": []
        })

    result = {
        "updated_at": datetime.now(beijing_tz).strftime("%Y-%m-%d %H:%M (北京时间)"),
        "companies": companies_data
    }

    with open("jobs.json", "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    print("全部更新完成！")

if __name__ == "__main__":
    main()
