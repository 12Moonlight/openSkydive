import pytest

from openskydive_bridge.gate import Decision, Gate, is_input, needs_confirmation, presses_keys


@pytest.mark.parametrize(
    "title",
    ["Send the reply", "Sending email to Mara", "Delete the file", "Empty the Trash", "Pay the invoice",
     "Confirm purchase", "Submit the order", "Enter the password", "Type the passcode"],
)
def test_risky_titles_need_confirmation(title):
    assert needs_confirmation(title, "app.element(3).click()")


@pytest.mark.parametrize("title", ["Clicking Export", "Reading the window", "Open the Sent folder", "Scroll down"])
def test_ordinary_titles_do_not(title):
    assert not needs_confirmation(title, "app.element(3).click()")


def test_a_read_only_call_never_needs_confirmation_whatever_its_title():
    assert not needs_confirmation("Check whether Send is enabled", "app.read()")


@pytest.mark.parametrize(
    "code",
    ["app.element(3).click()", "app.type_text('hi')", "computer.press_key('return')", "e.perform_action('press')",
     "app.scroll(0, -3)", "app.paste('x')", "app.drag(a, b)"],
)
def test_calls_that_send_input_are_recognised(code):
    assert is_input(code)


@pytest.mark.parametrize("code", ["app.read()", "computer.list_apps()", "app.read(view='both')", "print(1)"])
def test_calls_that_only_look_are_not_input(code):
    assert not is_input(code)


def test_act_mode_allows_ordinary_input():
    assert Gate("act").check("Clicking Export", "app.element(3).click()") == Decision.ALLOW


def test_act_mode_asks_before_a_risky_action():
    assert Gate("act").check("Send the reply", "app.element(3).click()") == Decision.CONFIRM


def test_act_mode_does_not_ask_when_confirmations_are_off():
    assert Gate("act", confirm=False).check("Send the reply", "app.element(3).click()") == Decision.ALLOW


@pytest.mark.parametrize("mode", ["dry", "guide"])
def test_dry_run_and_guide_refuse_input(mode):
    assert Gate(mode).check("Clicking Export", "app.element(3).click()") == Decision.REFUSE


@pytest.mark.parametrize("mode", ["dry", "guide"])
def test_dry_run_and_guide_still_let_the_agent_look(mode):
    assert Gate(mode).check("Reading the window", "app.read()") == Decision.ALLOW


def test_an_unknown_mode_is_an_error():
    with pytest.raises(ValueError):
        Gate("fly")


def test_a_risky_word_in_the_code_asks_even_when_the_title_is_bland():
    assert needs_confirmation("Clicking the button", "app.element('Send').click()")


def test_confirm_all_asks_before_every_input_step_whatever_its_title():
    gate = Gate("act", confirm_all=True)
    assert gate.check("Click the blue button", "app.element(42).click()") == Decision.CONFIRM
    assert gate.check("Type the name", "app.type_text('Mara')") == Decision.CONFIRM


def test_confirm_all_still_lets_a_look_run_without_asking():
    assert Gate("act", confirm_all=True).check("Reading the window", "app.read()") == Decision.ALLOW


@pytest.mark.parametrize("mode", ["dry", "guide"])
def test_confirm_all_does_not_make_dry_run_or_guide_act(mode):
    assert Gate(mode, confirm_all=True).check("Click OK", "app.element(1).click()") == Decision.REFUSE


@pytest.mark.parametrize(
    "code", ["computer.press_key('escape')", "app.press_key ('return')", "a.read(); b.press_key('tab')"]
)
def test_steps_that_press_keys_are_recognised(code):
    assert presses_keys(code)


@pytest.mark.parametrize("code", ["app.element(3).click()", "app.type_text('press_key')", "app.read()"])
def test_other_steps_do_not_press_keys(code):
    assert not presses_keys(code)
