from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from pytrends.request import TrendReq
import pandas as pd
from typing import List, Dict, Union

app = FastAPI()


class TrendInput(BaseModel):
    keyword: str
    country: str

class Google_Trends:
    def __init__(self):
        self.pytrend = TrendReq()

    def _build_payload_for_row(self, keyword: str, geo: str):
        kw_list = [keyword]
        self.pytrend.build_payload(kw_list, cat=0, geo=geo)

    def get_interest_by_region(self, input_data: List[TrendInput]) -> pd.DataFrame:
        master_df = pd.DataFrame()
        for item in input_data:
            try:
                self._build_payload_for_row(item.keyword, item.country)
                interest_df = self.pytrend.interest_by_region()
                interest_df['keyword'] = item.keyword
                interest_df['country'] = item.country
                interest_df.rename(columns={item.keyword: "value"}, inplace=True)
                master_df = pd.concat([master_df, interest_df], ignore_index=True)
            except Exception as e:
                print(f"Error getting interest by region for {item.keyword} in {item.country}: {e}")
        return master_df

    def get_interest_over_time(self, input_data: List[TrendInput]) -> pd.DataFrame:
        master_df = pd.DataFrame()
        for item in input_data:
            try:
                self._build_payload_for_row(item.keyword, item.country)
                interest_df = self.pytrend.interest_over_time()
                interest_df['keyword'] = item.keyword
                interest_df['country'] = item.country
                interest_df.rename(columns={item.keyword: "value"}, inplace=True)
                if "isPartial" in interest_df.columns:
                    interest_df.drop(["isPartial"], axis=1, inplace=True)
                master_df = pd.concat([master_df, interest_df], ignore_index=True)
            except Exception as e:
                print(f"Error getting interest over time for {item.keyword} in {item.country}: {e}")
        return master_df

    def get_related_queries(self, input_data: List[TrendInput]) -> pd.DataFrame:
        master_df = pd.DataFrame()
        for item in input_data:
            try:
                self._build_payload_for_row(item.keyword, item.country)
                related_queries_dict = self.pytrend.related_queries()
                df_by_categories_list = []
                if item.keyword in related_queries_dict and related_queries_dict[item.keyword]:
                    for category in related_queries_dict[item.keyword]:
                        df_by_category = related_queries_dict[item.keyword][category]
                        if not df_by_category.empty:
                            df_by_category["category"] = category
                            df_by_categories_list.append(df_by_category)
                
                if df_by_categories_list:
                    related_queries_df = pd.concat(df_by_categories_list, ignore_index=True)
                    related_queries_df['keyword'] = item.keyword
                    master_df = pd.concat([master_df, related_queries_df], ignore_index=True)
            except Exception as e:
                print(f"Error getting related queries for {item.keyword} in {item.country}: {e}")
        return master_df

    def get_related_topics(self, input_data: List[TrendInput]) -> pd.DataFrame:
        master_df = pd.DataFrame()
        for item in input_data:
            try:
                self._build_payload_for_row(item.keyword, item.country)
                related_topics_dict = self.pytrend.related_topics()
                df_by_categories_list = []
                if item.keyword in related_topics_dict and related_topics_dict[item.keyword]:
                    for category in related_topics_dict[item.keyword]:
                        df_by_category = related_topics_dict[item.keyword][category]
                        if not df_by_category.empty:
                            df_by_category["category"] = category
                            df_by_categories_list.append(df_by_category)
                
                if df_by_categories_list:
                    related_topics_df = pd.concat(df_by_categories_list, ignore_index=True)
                    related_topics_df['keyword'] = item.keyword
                    for col in ["link", "topic_mid", "hasData"]:
                        if col in related_topics_df.columns:
                            related_topics_df.drop([col], axis=1, inplace=True)
                    master_df = pd.concat([master_df, related_topics_df], ignore_index=True)
            except Exception as e:
                print(f"Error getting related topics for {item.keyword} in {item.country}: {e}")
        return master_df

gt = Google_Trends()

@app.post("/trends/interest-by-region", response_model=List[Dict[str, Union[str, int]]])
async def get_interest_by_region_api(input_data: List[TrendInput]):
  
    if not input_data:
        raise HTTPException(status_code=400, detail="Input data cannot be empty.")
    try:
        df = gt.get_interest_by_region(input_data)
        return df.reset_index().to_dict(orient='records')
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/trends/interest-over-time", response_model=List[Dict[str, Union[str, int]]])
async def get_interest_over_time_api(input_data: List[TrendInput]):

    if not input_data:
        raise HTTPException(status_code=400, detail="Input data cannot be empty.")
    try:
        df = gt.get_interest_over_time(input_data)
        df.index = df.index.astype(str)
        return df.reset_index().to_dict(orient='records')
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/trends/related-queries", response_model=List[Dict[str, Union[str, int]]])
async def get_related_queries_api(input_data: List[TrendInput]):
 
    if not input_data:
        raise HTTPException(status_code=400, detail="Input data cannot be empty.")
    try:
        df = gt.get_related_queries(input_data)
        return df.to_dict(orient='records')
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/trends/related-topics", response_model=List[Dict[str, Union[str, int]]])
async def get_related_topics_api(input_data: List[TrendInput]):

    if not input_data:
        raise HTTPException(status_code=400, detail="Input data cannot be empty.")
    try:
        df = gt.get_related_topics(input_data)
        return df.to_dict(orient='records')
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


#Input
""" [
  {
    "keyword": "international flights",
    "country": "US"
  },
  {
    "keyword": "travel insurance",
    "country": "GB"
  }
]
 """