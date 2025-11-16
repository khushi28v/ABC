"""
Agent-to-Agent (A2A) Communication Protocol

Enables agents to:
- Request work from other agents
- Share results
- Coordinate execution
- Handle dependencies
"""

import uuid
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, Optional, List
import structlog


logger = structlog.get_logger()


class A2AMessageType(Enum):
    """Types of A2A messages"""
    REQUEST = "request"
    RESPONSE = "response"
    ERROR = "error"
    STATUS = "status"
    BROADCAST = "broadcast"


@dataclass
class A2AMessage:
    """
    Message for agent-to-agent communication

    Structure follows a simple protocol:
    - sender: Agent name sending the message
    - receiver: Agent name receiving the message
    - type: Message type
    - payload: Message data
    - correlation_id: Links responses to requests
    """
    sender: str
    receiver: str
    type: A2AMessageType
    payload: Dict[str, Any]
    message_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    correlation_id: Optional[str] = None
    timestamp: datetime = field(default_factory=datetime.now)
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "message_id": self.message_id,
            "correlation_id": self.correlation_id,
            "sender": self.sender,
            "receiver": self.receiver,
            "type": self.type.value,
            "payload": self.payload,
            "timestamp": self.timestamp.isoformat(),
            "metadata": self.metadata
        }

    @classmethod
    def create_request(
        cls,
        sender: str,
        receiver: str,
        payload: Dict[str, Any]
    ) -> "A2AMessage":
        """Create a request message"""
        return cls(
            sender=sender,
            receiver=receiver,
            type=A2AMessageType.REQUEST,
            payload=payload
        )

    @classmethod
    def create_response(
        cls,
        sender: str,
        receiver: str,
        payload: Dict[str, Any],
        correlation_id: str
    ) -> "A2AMessage":
        """Create a response message"""
        return cls(
            sender=sender,
            receiver=receiver,
            type=A2AMessageType.RESPONSE,
            payload=payload,
            correlation_id=correlation_id
        )

    @classmethod
    def create_error(
        cls,
        sender: str,
        receiver: str,
        error: str,
        correlation_id: Optional[str] = None
    ) -> "A2AMessage":
        """Create an error message"""
        return cls(
            sender=sender,
            receiver=receiver,
            type=A2AMessageType.ERROR,
            payload={"error": error},
            correlation_id=correlation_id
        )


class A2AProtocol:
    """
    Agent-to-Agent communication protocol handler

    Features:
    - Message routing
    - Request/response correlation
    - Message history
    - Broadcast support
    """

    def __init__(self):
        self.message_history: List[A2AMessage] = []
        self.pending_requests: Dict[str, A2AMessage] = {}
        self.logger = logger.bind(component="a2a_protocol")

    def send_request(
        self,
        sender: str,
        receiver: str,
        payload: Dict[str, Any]
    ) -> A2AMessage:
        """
        Send a request from one agent to another

        Args:
            sender: Sending agent name
            receiver: Receiving agent name
            payload: Request data

        Returns:
            The created message
        """
        message = A2AMessage.create_request(sender, receiver, payload)

        self.message_history.append(message)
        self.pending_requests[message.message_id] = message

        self.logger.info(
            "a2a_request_sent",
            message_id=message.message_id,
            sender=sender,
            receiver=receiver
        )

        return message

    def send_response(
        self,
        sender: str,
        receiver: str,
        payload: Dict[str, Any],
        correlation_id: str
    ) -> A2AMessage:
        """
        Send a response to a previous request

        Args:
            sender: Sending agent name
            receiver: Receiving agent name
            payload: Response data
            correlation_id: ID of the original request

        Returns:
            The created message
        """
        message = A2AMessage.create_response(
            sender,
            receiver,
            payload,
            correlation_id
        )

        self.message_history.append(message)

        # Remove from pending
        if correlation_id in self.pending_requests:
            del self.pending_requests[correlation_id]

        self.logger.info(
            "a2a_response_sent",
            message_id=message.message_id,
            correlation_id=correlation_id,
            sender=sender,
            receiver=receiver
        )

        return message

    def send_error(
        self,
        sender: str,
        receiver: str,
        error: str,
        correlation_id: Optional[str] = None
    ) -> A2AMessage:
        """
        Send an error message

        Args:
            sender: Sending agent name
            receiver: Receiving agent name
            error: Error description
            correlation_id: Optional request ID this error relates to

        Returns:
            The created message
        """
        message = A2AMessage.create_error(
            sender,
            receiver,
            error,
            correlation_id
        )

        self.message_history.append(message)

        if correlation_id and correlation_id in self.pending_requests:
            del self.pending_requests[correlation_id]

        self.logger.error(
            "a2a_error_sent",
            message_id=message.message_id,
            sender=sender,
            receiver=receiver,
            error=error
        )

        return message

    def get_messages_for_agent(self, agent_name: str) -> List[A2AMessage]:
        """Get all messages for a specific agent"""
        return [
            msg for msg in self.message_history
            if msg.receiver == agent_name
        ]

    def get_conversation(
        self,
        agent1: str,
        agent2: str
    ) -> List[A2AMessage]:
        """Get all messages between two agents"""
        return [
            msg for msg in self.message_history
            if (msg.sender == agent1 and msg.receiver == agent2) or
               (msg.sender == agent2 and msg.receiver == agent1)
        ]

    def get_request_by_id(self, message_id: str) -> Optional[A2AMessage]:
        """Get a specific request message"""
        return self.pending_requests.get(message_id)

    def get_response_for_request(
        self,
        request_id: str
    ) -> Optional[A2AMessage]:
        """Get the response for a specific request"""
        for msg in reversed(self.message_history):
            if (msg.type == A2AMessageType.RESPONSE and
                msg.correlation_id == request_id):
                return msg
        return None

    def get_message_history(
        self,
        sender: Optional[str] = None,
        receiver: Optional[str] = None,
        message_type: Optional[A2AMessageType] = None
    ) -> List[A2AMessage]:
        """
        Get filtered message history

        Args:
            sender: Filter by sender (optional)
            receiver: Filter by receiver (optional)
            message_type: Filter by type (optional)

        Returns:
            Filtered list of messages
        """
        messages = self.message_history

        if sender:
            messages = [m for m in messages if m.sender == sender]

        if receiver:
            messages = [m for m in messages if m.receiver == receiver]

        if message_type:
            messages = [m for m in messages if m.type == message_type]

        return messages

    def get_statistics(self) -> Dict[str, Any]:
        """Get A2A communication statistics"""
        total_messages = len(self.message_history)
        pending = len(self.pending_requests)

        type_counts = {}
        for msg in self.message_history:
            type_name = msg.type.value
            type_counts[type_name] = type_counts.get(type_name, 0) + 1

        return {
            "total_messages": total_messages,
            "pending_requests": pending,
            "message_types": type_counts,
            "agents_involved": len(set(
                [m.sender for m in self.message_history] +
                [m.receiver for m in self.message_history]
            ))
        }

    def clear_history(self) -> None:
        """Clear all message history"""
        self.message_history.clear()
        self.pending_requests.clear()
        self.logger.info("a2a_history_cleared")
