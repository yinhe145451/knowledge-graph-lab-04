"""从受控中文短句抽取标准化的主语、关系、宾语三元组。"""
import argparse
import json
import re
from pathlib import Path

ENTITY = r"[\u3400-\u9fffA-Za-z0-9·]+?"
RULES = [
    ("capital_of", "{s}是{o}的首都"),
    ("is_a", "{s}是(?P<object>水果|动物|植物)"),
    ("likes", "{s}喜欢{o}"),
    ("born_in", "{s}出生于{o}"),
    ("located_in", "{s}坐落于{o}"),
    ("founded", "{s}创立了{o}"),
    ("works_for", "{s}任职于{o}"),
    ("graduated_from", "{s}毕业于{o}"),
    ("author_of", "{s}撰写了{o}"),
    ("subsidiary_of", "{s}隶属于{o}"),
    ("developed", "{s}研发了{o}"),
    ("friend_of", "{s}和{o}是朋友"),
]
PATTERNS = [
    (relation, re.compile(pattern.format(
        s=f"(?P<subject>{ENTITY})", o=f"(?P<object>{ENTITY})"
    )))
    for relation, pattern in RULES
]
NEGATION = re.compile(r"不喜欢|未曾|并非|没有|不是|不在|并未|从未")


def extract_relation(sentence):
    """匹配句子模板，返回一个三元组或 None。"""
    text = sentence.strip().rstrip("。！？!?")
    if NEGATION.search(text):
        return None
    for label, pattern in PATTERNS:
        match = pattern.fullmatch(text)
        if match:
            return {
                "subject": match["subject"],
                "relation": label,
                "object": match["object"],
            }
    return None


def main():
    folder = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=folder / "短句.json")
    parser.add_argument("--output", type=Path, default=folder / "抽取结果.json")
    args = parser.parse_args()

    records = json.loads(args.input.read_text(encoding="utf-8-sig"))
    if not isinstance(records, list):
        parser.error("输入应为 JSON 数组")
    results = []
    for index, entry in enumerate(records, 1):
        if not isinstance(entry, dict) or not isinstance(entry.get("text"), str):
            parser.error(f"第 {index} 条应包含字符串字段 text")
        triple = extract_relation(entry["text"])
        results.append({"text": entry["text"], "triple": triple})
        shown = "未匹配" if triple is None else " - ".join(triple.values())
        print(f"{index:02d} {shown}")

    matched = [row["triple"] for row in results if row["triple"] is not None]
    print(f"输入 {len(results)} 条短句，命中 {len(matched)} 条，"
          f"覆盖 {len({triple['relation'] for triple in matched})} 种关系。")
    args.output.write_text(
        json.dumps(results, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
