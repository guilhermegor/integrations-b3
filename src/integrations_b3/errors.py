"""Errors every client of this package raises."""

from __future__ import annotations


class IntegrationsB3Error(Exception):
    """Base of every error of this package."""


class RequestError(IntegrationsB3Error):
    """A call that B3 refused or that never got an answer.

    Parameters
    ----------
    message : str
        What was refused, with B3's own message when there is one.
    status : int or None, optional
        HTTP status of a refused answer, or of an accepted one that is not JSON; ``None`` when
        there was no answer, or when its JSON does not have the expected fields.
    """

    def __init__(self, message: str, *, status: int | None = None) -> None:
        """Keep the HTTP status next to the message.

        Parameters
        ----------
        message : str
            What was refused.
        status : int or None, optional
            HTTP status of the answer.
        """
        super().__init__(message)
        self.status = status


class AuthenticationError(RequestError):
    """Refused credentials, or a session that is no longer valid."""


class SimulationError(IntegrationsB3Error):
    """A portfolio the margin simulator or the RCF simulator did not calculate."""


class PortalError(IntegrationsB3Error):
    """A step of a B3 portal that did not complete.

    Parameters
    ----------
    step : str
        What was being done.
    reason : str
        Why it stopped.
    """

    def __init__(self, step: str, reason: str) -> None:  # noqa: PLR0917 -- rebuilt from both
        """Keep the step next to the message.

        Parameters
        ----------
        step : str
            What was being done.
        reason : str
            Why it stopped.
        """
        super().__init__(step, reason)
        self.step = step
        self.reason = reason

    def __str__(self) -> str:
        """Join the step and the reason.

        Returns
        -------
        str
            The message.
        """
        return f"{self.step}: {self.reason}"


class LayoutError(IntegrationsB3Error):
    """A file that does not follow its layout; the message names the line and the problem."""
