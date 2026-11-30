

import re

from sqlalchemy.orm import Session

from app.models import Memory



def save_memory(
    db: Session,
    category: str,
    content: str,
) -> Memory:
    """Save a memory unless an identical one already exists."""

    normalized_category = category.strip().lower()
    normalized_content = " ".join(content.strip().split())

    # Check for an existing memory in the same category
    existing_memories = (
        db.query(Memory)
        .filter(
            Memory.category == normalized_category,
        )
        .all()
    )

    for memory in existing_memories:
        existing_content = " ".join(
            memory.content.strip().split()
        )

        if existing_content.casefold() == (
            normalized_content.casefold()
        ):
            return memory

    # Create a new memory if no duplicate exists
    memory = Memory(
        category=normalized_category,
        content=normalized_content,
    )

    db.add(memory)
    db.commit()
    db.refresh(memory)

    return memory

def extract_explicit_memory_request(
    message: str,
) -> str | None:
    """Extract information the user explicitly asks CLEO to remember."""

    pattern = r"^(?:please\s+)?remember that\s+(.+?)\s*[.!?]*$"

    match = re.match(
        pattern,
        message.strip(),
        flags=re.IGNORECASE,
    )

    if match is None:
        return None

    content = match.group(1).strip()

    if not content:
        return None

    return content

def get_all_memories(db: Session) -> list[Memory]:
    """Retrieve all saved memories."""

    return (
        db.query(Memory)
        .order_by(Memory.created_at.desc())
        .all()
    )


def delete_memory(
    db: Session,
    memory_id: int,
) -> bool:
    """Delete a memory by its ID."""

    memory = (
        db.query(Memory)
        .filter(Memory.id == memory_id)
        .first()
    )

    if memory is None:
        return False

    db.delete(memory)
    db.commit()

    return True

def update_memory(
    db: Session,
    memory_id: int,
    content: str,
) -> bool:
    """Update an existing memory without creating duplicates."""

    memory = (
        db.query(Memory)
        .filter(Memory.id == memory_id)
        .first()
    )

    if memory is None:
        return False

    normalized_content = " ".join(content.strip().split())

    if not normalized_content:
        return False

    # Check whether another memory already has this content
    existing_memories = (
        db.query(Memory)
        .filter(
            Memory.category == memory.category,
            Memory.id != memory_id,
        )
        .all()
    )

    for existing_memory in existing_memories:
        existing_content = " ".join(
            existing_memory.content.strip().split()
        )

        if existing_content.casefold() == (
            normalized_content.casefold()
        ):
            return False

    memory.content = normalized_content

    db.commit()
    db.refresh(memory)

    return True