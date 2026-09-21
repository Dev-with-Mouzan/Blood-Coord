# WebSocket + REST chat endpoints

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.crud.blood_request import get_blood_request_by_public_id
from app.crud.chat import (
    create_message,
    get_messages_for_thread,
    get_or_create_thread,
    get_thread_by_public_id,
    get_threads_for_donor,
    get_threads_for_requester,
)
from app.crud.donor import get_donor_by_public_id
from app.crud.donor_request import get_donor_request_by_donor_and_blood_request
from app.crud.requester import get_requester_by_public_id
from app.dependencies import get_current_donor_or_requester
from app.models.blood_request import BloodRequest
from app.models.donor import Donor
from app.models.requester import Requester
from app.models.chat import Message, ChatThread
from app.models.notification import Notification
from app.schemas.chat import ChatThreadCreate, ChatThreadOut, MessageCreate, MessageOut

router = APIRouter(prefix="/chat", tags=["chat"])


def _check_participant(thread, role, user):
    if role == "donor" and thread.donor_id == user.id:
        return
    if role == "requester" and thread.requester_id == user.id:
        return
    raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not a participant in this thread")


def _create_message_notification(db: Session, thread: ChatThread, sender_role: str, content: str):
    """Create a notification for the recipient when a message is sent."""
    if sender_role == "donor":
        # Notify requester
        requester = db.query(Requester).filter(Requester.id == thread.requester_id).first()
        donor = db.query(Donor).filter(Donor.id == thread.donor_id).first()
        notif = Notification(
            requester_id=thread.requester_id,
            title=f"New message from {donor.name if donor else 'Donor'}",
            message=content[:100],
            type="chat_message",
            blood_request_id=thread.blood_request_id,
        )
    else:
        # Notify donor
        donor = db.query(Donor).filter(Donor.id == thread.donor_id).first()
        requester = db.query(Requester).filter(Requester.id == thread.requester_id).first()
        notif = Notification(
            donor_id=thread.donor_id,
            title=f"New message from {requester.name if requester else 'Requester'}",
            message=content[:100],
            type="chat_message",
            blood_request_id=thread.blood_request_id,
        )
    db.add(notif)
    # Don't commit here - let the caller handle the transaction


@router.post("/threads", response_model=ChatThreadOut, status_code=status.HTTP_201_CREATED)
def create_thread(
    payload: ChatThreadCreate,
    auth=Depends(get_current_donor_or_requester),
    db: Session = Depends(get_db),
):
    role, user = auth

    blood_request = get_blood_request_by_public_id(db, payload.request_public_id)
    if blood_request is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Blood request not found")

    if role == "requester":
        if blood_request.requester_id != user.id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not your blood request")

        if not payload.donor_public_id:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="donor_public_id required")

        donor = get_donor_by_public_id(db, payload.donor_public_id)
        if donor is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Donor not found")

        dr = get_donor_request_by_donor_and_blood_request(db, donor.id, blood_request.id)
        if not dr or dr.status != "ACCEPTED":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Chat not available until donor accepts your request",
            )

        thread = get_or_create_thread(db, donor.id, user.id, blood_request.id)

    elif role == "donor":
        dr = get_donor_request_by_donor_and_blood_request(db, user.id, blood_request.id)
        if not dr or dr.status != "ACCEPTED":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Chat not available until you accept this request",
            )

        thread = get_or_create_thread(db, user.id, blood_request.requester_id, blood_request.id)

    else:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Invalid role")

    return thread


@router.get("/threads")
def list_threads(
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
    auth=Depends(get_current_donor_or_requester),
    db: Session = Depends(get_db),
):
    role, user = auth

    if role == "donor":
        threads = get_threads_for_donor(db, user.id, limit=limit, offset=offset)
        result = []
        for thread in threads:
            requester = db.query(Requester).filter(Requester.id == thread.requester_id).first()
            messages = sorted(thread.messages, key=lambda m: m.created_at, reverse=True)
            last_msg = messages[0] if messages else None
            unread_count = sum(
                1 for m in messages
                if m.sender_role == "requester" and not m.is_read
            )
            result.append({
                "public_id": str(thread.public_id),
                "participant_name": requester.name if requester else "Unknown",
                "donor_blood_group": "",
                "last_message": last_msg.content if last_msg else "",
                "last_message_time": last_msg.created_at.isoformat() if last_msg else "",
                "unread_count": unread_count,
            })
        return result

    elif role == "requester":
        threads = get_threads_for_requester(db, user.id, limit=limit, offset=offset)
        result = []
        for thread in threads:
            donor = db.query(Donor).filter(Donor.id == thread.donor_id).first()
            messages = sorted(thread.messages, key=lambda m: m.created_at, reverse=True)
            last_msg = messages[0] if messages else None
            unread_count = sum(
                1 for m in messages
                if m.sender_role == "donor" and not m.is_read
            )
            result.append({
                "public_id": str(thread.public_id),
                "participant_name": donor.name if donor else "Unknown",
                "donor_blood_group": donor.blood_group if donor else "",
                "last_message": last_msg.content if last_msg else "",
                "last_message_time": last_msg.created_at.isoformat() if last_msg else "",
                "unread_count": unread_count,
            })
        return result

    return []


@router.post("/threads/{thread_public_id}/messages", response_model=MessageOut, status_code=status.HTTP_201_CREATED)
def send_message(
    thread_public_id: str,
    payload: MessageCreate,
    auth=Depends(get_current_donor_or_requester),
    db: Session = Depends(get_db),
):
    role, user = auth
    thread = get_thread_by_public_id(db, thread_public_id)
    if thread is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Thread not found")

    _check_participant(thread, role, user)

    blood_request = db.query(BloodRequest).filter(BloodRequest.id == thread.blood_request_id).first()
    if blood_request and blood_request.status in ("FULFILLED", "CLOSED"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="This blood request has been {} and is no longer accepting messages.".format(
                blood_request.status.lower()
            ),
        )

    message = create_message(db, thread.id, role, payload.content)

    # Create notification for the recipient (non-blocking)
    try:
        _create_message_notification(db, thread, role, payload.content)
    except Exception as e:
        import logging
        logging.warning(f"Notification error: {e}")

    return message


@router.get("/threads/{thread_public_id}/messages", response_model=list[MessageOut])
def read_messages(
    thread_public_id: str,
    auth=Depends(get_current_donor_or_requester),
    db: Session = Depends(get_db),
):
    role, user = auth
    thread = get_thread_by_public_id(db, thread_public_id)
    if thread is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Thread not found")

    _check_participant(thread, role, user)

    # Mark messages from the other party as read
    if role == "donor":
        db.query(Message).filter(
            Message.thread_id == thread.id,
            Message.sender_role == "requester",
            Message.is_read.is_(False),
        ).update({"is_read": True})
    else:
        db.query(Message).filter(
            Message.thread_id == thread.id,
            Message.sender_role == "donor",
            Message.is_read.is_(False),
        ).update({"is_read": True})
    db.commit()

    return get_messages_for_thread(db, thread.id)