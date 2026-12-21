import duckdb,sys
ym=sys.argv[1]; c=duckdb.connect(); c.execute("load httpfs; set threads=3; set http_timeout=120000; set TimeZone='UTC'")
f=f"https://huggingface.co/datasets/open-index/hacker-news/resolve/main/data/{ym[:4]}/{ym}.parquet"
ai=r"\b(ai|a\.i\.|llms?|language models?|gpt|chatgpt|copilot|generative|machine learning)\b"
cd=r"\b(cod(e|ing|er|ers|ebase)|programm(er|ers|ing)|developers?|software engineers?|engineering|refactor\w*|pull requests?|ide)\b"
c.execute(f"copy (select * from (select id,type,epoch(time)::bigint t,\"by\" u,parent,regexp_replace(regexp_replace(coalesce(title,'')||' '||coalesce(text,''),'<[^>]+>',' ','g'),'&#x27;','''','g') x from read_parquet('{f}') where type in (1,2)) where regexp_matches(lower(x),'{ai}') and regexp_matches(lower(x),'{cd}')) to 'data/interim/s1_probe/t/{ym}.parquet'")
print(ym,c.execute(f"select count(*),median(length(x)) from 'data/interim/s1_probe/t/{ym}.parquet'").fetchone(),flush=True)
