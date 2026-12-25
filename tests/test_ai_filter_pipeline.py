import unittest

from trendradar.ai.filter import AIFilterResult
from trendradar.ai.filter_pipeline import AIFilterPipeline


class AIFilterPipelineCapTests(unittest.TestCase):
    def test_incremental_output_respects_global_cap_across_sources(self):
        config = {
            "AI_FILTER": {"MIN_SCORE": 0.85, "MAX_PUSH_ITEMS": 3},
            "RSS": {"ENABLED": False},
            "TIMEZONE": "UTC",
        }
        pipeline = AIFilterPipeline(config, storage_manager=None, get_time_func=lambda: None)
        result = AIFilterResult(
            tags=[
                {
                    "tag": "C5候选",
                    "position": 1,
                    "items": [
                        {
                            "title": "Hot lower",
                            "source_id": "weibo",
                            "source_name": "微博",
                            "url": "https://example.com/hot-lower",
                            "source_type": "hotlist",
                            "relevance_score": 0.90,
                        },
                        {
                            "title": "RSS top",
                            "source_id": "variety",
                            "source_name": "Variety",
                            "url": "https://example.com/rss-top",
                            "first_time": "",
                            "source_type": "rss",
                            "relevance_score": 0.95,
                        },
                        {
                            "title": "Hot top",
                            "source_id": "weibo",
                            "source_name": "微博",
                            "url": "https://example.com/hot-top",
                            "source_type": "hotlist",
                            "relevance_score": 0.96,
                        },
                        {
                            "title": "Hot third",
                            "source_id": "weibo",
                            "source_name": "微博",
                            "url": "https://example.com/hot-third",
                            "source_type": "hotlist",
                            "relevance_score": 0.92,
                        },
                        {
                            "title": "RSS fourth",
                            "source_id": "deadline",
                            "source_name": "Deadline",
                            "url": "https://example.com/rss-fourth",
                            "first_time": "",
                            "source_type": "rss",
                            "relevance_score": 0.88,
                        },
                    ],
                }
            ]
        )

        hotlist, rss, rss_new = pipeline.convert_to_report_data(
            result,
            mode="incremental",
            new_titles={
                "weibo": {
                    "Hot top",
                    "Hot third",
                    "Hot lower",
                }
            },
            rss_new_urls={
                "https://example.com/rss-top",
                "https://example.com/rss-fourth",
            },
        )

        selected = [
            title["title"]
            for stat in hotlist + rss
            for title in stat["titles"]
        ]
        self.assertEqual(
            selected,
            ["Hot top", "Hot third", "RSS top"],
        )
        self.assertEqual(sum(stat["count"] for stat in hotlist), 2)
        self.assertEqual(sum(stat["count"] for stat in rss), 1)
        self.assertEqual(sum(stat["count"] for stat in rss_new), 1)


if __name__ == "__main__":
    unittest.main()
