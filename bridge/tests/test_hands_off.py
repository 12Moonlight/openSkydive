"""When your own mouse or keyboard should pause the agent, and when it should not."""

from openskydive_bridge.hands_off import ACTIVE_WITHIN, GRACE, HandsOff


class Desk:
    """A clock and the time of the last input, both set by the test."""

    def __init__(self):
        self.now = 100.0
        self.last_input: float | None = 0.0

    def clock(self) -> float:
        return self.now

    def idle(self) -> float | None:
        return None if self.last_input is None else self.now - self.last_input


def watching(desk: Desk) -> HandsOff:
    hands = HandsOff(desk.idle, desk.clock)
    hands.started()
    return hands


def test_no_input_lately_means_you_are_not_using_the_desktop():
    desk = Desk()
    hands = watching(desk)
    desk.now += 10
    assert not hands.user_active()


def test_moving_the_mouse_just_before_a_step_means_you_are():
    desk = Desk()
    hands = watching(desk)
    desk.now += 10
    desk.last_input = desk.now - 1
    assert hands.user_active()


def test_input_older_than_the_window_does_not_count():
    desk = Desk()
    hands = watching(desk)
    desk.now += 10
    desk.last_input = desk.now - ACTIVE_WITHIN - 0.1
    assert not hands.user_active()


def test_typing_the_task_and_pressing_enter_does_not_count():
    desk = Desk()
    desk.last_input = desk.now - 0.05
    hands = watching(desk)
    desk.now += 1.0
    assert not hands.user_active()


def test_input_just_after_the_start_is_still_part_of_sending_it():
    desk = Desk()
    hands = watching(desk)
    desk.last_input = desk.now + GRACE - 0.1
    desk.now += GRACE
    assert not hands.user_active()


def test_pressing_resume_does_not_pause_again():
    desk = Desk()
    hands = watching(desk)
    desk.now += 10
    desk.last_input = desk.now
    hands.started()
    desk.now += 0.5
    assert not hands.user_active()


def test_the_agents_own_clicks_do_not_count():
    desk = Desk()
    hands = watching(desk)
    desk.now += 10
    hands.acting()
    desk.last_input = desk.now + 0.2
    desk.now += 0.4
    hands.acted()
    desk.now += 1.0
    assert not hands.user_active()


def test_input_after_the_agents_click_is_yours():
    desk = Desk()
    hands = watching(desk)
    desk.now += 10
    hands.acting()
    desk.now += 0.4
    hands.acted()
    desk.now += 1.5
    desk.last_input = desk.now - 0.2
    assert hands.user_active()


def test_without_a_way_to_tell_it_never_pauses():
    desk = Desk()
    desk.last_input = None
    hands = watching(desk)
    desk.now += 10
    assert not hands.user_active()
    assert not HandsOff(None, desk.clock).user_active()


def test_input_while_the_agent_is_still_clicking_is_the_agents():
    desk = Desk()
    hands = watching(desk)
    desk.now += 10
    hands.acting()
    desk.now += 0.3
    desk.last_input = desk.now
    assert not hands.user_active()
