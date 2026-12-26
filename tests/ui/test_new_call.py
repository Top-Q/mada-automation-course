import uuid

import pytest
from playwright.sync_api import Page, expect

from pages import CommandCenterPage, DispatchDialog, IncidentCard, IntakeDialog


@pytest.mark.ui
def test_create_incident(page: Page) -> None:
    title: str = f"My emergency {uuid.uuid4().hex[:6]}"

    # Given a clean Mada (otherwise each run leaves an ambulance stuck ON_SCENE)
    expect(page.request.post("http://localhost:3001/api/qa/reset")).to_be_ok()
    # And the command center is open
    command_center: CommandCenterPage = CommandCenterPage(page).open()

    # When the dispatcher takes a new call with a title, medium priority and notes
    intake: IntakeDialog = command_center.new_call()
    intake.title(title)
    intake.priority("MEDIUM")
    intake.notes("Dispatch notes")
    command_center = intake.intake_call()

    # Then the call is reported
    incident: IncidentCard = command_center.incident(title)
    expect(incident.card).to_contain_text("REPORTED")

    # When an ambulance is dispatched to it
    dispatch: DispatchDialog = incident.dispatch()
    command_center = dispatch.authorize_dispatch()

    # Then the call is dispatched
    incident = command_center.incident(title)
    expect(incident.card).to_contain_text("DISPATCHED")

    # When the call is resolved
    incident.resolve()

    # Then it leaves the queue
    expect(incident.card).to_be_hidden()
