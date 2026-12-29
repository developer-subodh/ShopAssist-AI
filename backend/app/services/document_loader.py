
from pathlib import Path
import re


BASE_DIR = Path(__file__).resolve().parents[2]
KNOWLEDGE_BASE_DIR = BASE_DIR / "ShopAssist_Policy_Knowledge_Base"

POLICY_TYPES = {
    "01_returns_and_refunds.md": "returns",
    "02_damaged_defective_or_wrong_product.md": "damaged",
    "03_shipping_and_delivery.md": "shipping",
    "04_order_cancellation.md": "cancellation",
    "05_warranty_and_repair.md": "warranty",
    "06_payment_and_billing.md": "payment",
    "07_customer_support_and_privacy.md": "support",
}


def load_documents() -> list[dict]:

    documents = []

    for file_path in sorted(KNOWLEDGE_BASE_DIR.glob("*.md")):

        if file_path.name.lower() == "readme.md":
            continue

        content = file_path.read_text(
            encoding="utf-8"
        ).strip()

        if not content:
            continue

        documents.append({
            "source": file_path.name,
            "policy_type": POLICY_TYPES.get(
                file_path.name,
                "general"
            ),
            "content": content
        })

    return documents


def extract_sections(content: str) -> list[dict]:
    """
    Markdown headings ke according document ko sections mein divide karta hai.
    Heading hierarchy aur paragraph/list blocks preserve hote hain.
    """

    sections = []

    heading_stack = []
    current_blocks = []
    current_block_lines = []

    def save_block():

        nonlocal current_block_lines

        block = "\n".join(current_block_lines).strip()

        if block:
            current_blocks.append(block)

        current_block_lines = []

    def save_section():

        nonlocal current_blocks

        if current_blocks:

            sections.append({
                "section": (
                    heading_stack[-1]
                    if heading_stack
                    else "General"
                ),
                "heading_context": "\n".join(
                    heading_stack
                ),
                "blocks": current_blocks
            })

        current_blocks = []

    for line in content.splitlines():

        heading_match = re.match(
            r"^(#{1,6})\s+(.+?)\s*$",
            line
        )

        if heading_match:

            save_block()
            save_section()

            level = len(heading_match.group(1))
            heading = heading_match.group(2).strip()

            heading_stack = heading_stack[:level - 1]
            heading_stack.append(line.strip())

        elif not line.strip():

            save_block()

        else:

            current_block_lines.append(line)

    save_block()
    save_section()

    return sections


def chunk_documents(
    documents: list[dict],
    chunk_size: int = 1200
) -> list[dict]:
    """
    Sections aur complete paragraph/list blocks ko preserve karke chunks banata hai.
    Koi paragraph ya bullet-list block beech mein split nahi hota.
    """

    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than zero")

    chunks = []

    for document in documents:

        sections = extract_sections(
            document["content"]
        )

        chunk_number = 1

        for section in sections:

            heading_context = section["heading_context"]

            current_blocks = []
            current_length = len(heading_context)

            for block in section["blocks"]:

                block_length = len(block) + 2

                if (
                    current_blocks
                    and current_length + block_length > chunk_size
                ):

                    chunks.append({
                        "chunk_id": (
                            f"{Path(document['source']).stem}_"
                            f"{chunk_number}"
                        ),
                        "source": document["source"],
                        "policy_type": document["policy_type"],
                        "section": section["section"],
                        "text": (
                            heading_context
                            + "\n\n"
                            + "\n\n".join(current_blocks)
                        )
                    })

                    chunk_number += 1
                    current_blocks = []
                    current_length = len(heading_context)

                current_blocks.append(block)
                current_length += block_length

            if current_blocks:

                chunks.append({
                    "chunk_id": (
                        f"{document['policy_type']}_"
                        f"{chunk_number}"
                    ),
                    "source": document["source"],
                    "policy_type": document["policy_type"],
                    "section": section["section"],
                    "text": (
                        heading_context
                        + "\n\n"
                        + "\n\n".join(current_blocks)
                    )
                })

                chunk_number += 1

    return chunks
