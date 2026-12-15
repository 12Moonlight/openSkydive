//! Where the bar sits: centred at the top of the screen, just under the menu bar.

pub const GAP_BELOW_MENU_BAR: f64 = 16.0;

/// A rectangle in logical (scale-independent) pixels.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct Area {
    pub x: f64,
    pub y: f64,
    pub w: f64,
    pub h: f64,
}

/// The top-left corner for a bar of the given size on the given work area.
pub fn bar_origin(work_area: Area, width: f64) -> (f64, f64) {
    let x = work_area.x + ((work_area.w - width) / 2.0).max(0.0);
    (x, work_area.y + GAP_BELOW_MENU_BAR)
}

pub const POPOVER_GAP: f64 = 6.0;

/// Where a popover goes for a tray icon: below it when the icon is in the top half, above it otherwise,
/// centred on the icon but kept inside the work area.
pub fn popover_origin(icon: Area, work_area: Area, width: f64, height: f64) -> (f64, f64) {
    let centred = icon.x + icon.w / 2.0 - width / 2.0;
    let x = centred.min(work_area.x + work_area.w - width).max(work_area.x);
    let icon_at_top = icon.y + icon.h / 2.0 < work_area.y + work_area.h / 2.0;
    let y = if icon_at_top {
        icon.y + icon.h + POPOVER_GAP
    } else {
        icon.y - height - POPOVER_GAP
    };
    (x, y)
}

/// The size the bar may take on the given work area.
pub fn clamp_size(work_area: Area, width: f64, height: f64) -> (f64, f64) {
    (width.min(work_area.w), height.min(work_area.h - GAP_BELOW_MENU_BAR))
}

/// Where the bar was last put and how big it was: `(x, y, w, h)` in logical pixels.
pub type Placement = (f64, f64, f64, f64);

/// Whether the window must be moved or resized; asking the window to stay put still redraws it.
pub fn needs_move(last: Option<Placement>, next: Placement) -> bool {
    let Some((x, y, w, h)) = last else {
        return true;
    };
    let (nx, ny, nw, nh) = next;
    [(x, nx), (y, ny), (w, nw), (h, nh)]
        .iter()
        .any(|(a, b)| (a - b).abs() >= 0.5)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn the_first_placement_always_moves() {
        assert!(needs_move(None, (10.0, 20.0, 520.0, 48.0)));
    }

    #[test]
    fn the_same_placement_does_not_move() {
        let at = (1020.0, 41.0, 520.0, 48.0);
        assert!(!needs_move(Some(at), at));
    }

    #[test]
    fn a_change_in_height_alone_moves() {
        assert!(needs_move(
            Some((1020.0, 41.0, 520.0, 48.0)),
            (1020.0, 41.0, 520.0, 96.0)
        ));
    }

    #[test]
    fn less_than_half_a_pixel_does_not_move() {
        assert!(!needs_move(
            Some((1020.0, 41.0, 520.0, 48.0)),
            (1020.2, 41.0, 520.0, 48.3)
        ));
    }

    const SCREEN: Area = Area {
        x: 0.0,
        y: 25.0,
        w: 1440.0,
        h: 875.0,
    };

    #[test]
    fn the_bar_is_centred_horizontally() {
        assert_eq!(bar_origin(SCREEN, 400.0).0, 520.0);
    }

    #[test]
    fn the_bar_sits_just_below_the_top_of_the_work_area() {
        assert_eq!(bar_origin(SCREEN, 400.0).1, 41.0);
    }

    #[test]
    fn a_second_screen_to_the_right_is_offset_by_its_origin() {
        let right = Area {
            x: 1440.0,
            y: 0.0,
            w: 1920.0,
            h: 1080.0,
        };
        assert_eq!(bar_origin(right, 400.0), (2200.0, 16.0));
    }

    #[test]
    fn a_bar_wider_than_the_screen_starts_at_its_left_edge() {
        assert_eq!(bar_origin(SCREEN, 2000.0).0, 0.0);
    }

    const MAC_ICON: Area = Area {
        x: 1200.0,
        y: 0.0,
        w: 24.0,
        h: 24.0,
    };
    const WINDOWS_ICON: Area = Area {
        x: 1700.0,
        y: 1050.0,
        w: 24.0,
        h: 30.0,
    };
    const FULL_HD: Area = Area {
        x: 0.0,
        y: 0.0,
        w: 1920.0,
        h: 1040.0,
    };

    #[test]
    fn a_popover_hangs_below_an_icon_at_the_top() {
        assert_eq!(popover_origin(MAC_ICON, SCREEN, 400.0, 100.0), (1012.0, 30.0));
    }

    #[test]
    fn a_popover_sits_above_an_icon_at_the_bottom() {
        assert_eq!(popover_origin(WINDOWS_ICON, FULL_HD, 400.0, 100.0), (1512.0, 944.0));
    }

    #[test]
    fn a_popover_stays_on_screen_at_the_right_edge() {
        let corner = Area {
            x: 1430.0,
            y: 0.0,
            w: 24.0,
            h: 24.0,
        };
        assert_eq!(popover_origin(corner, SCREEN, 400.0, 100.0).0, 1040.0);
    }

    #[test]
    fn a_popover_stays_on_screen_at_the_left_edge() {
        let corner = Area {
            x: 0.0,
            y: 0.0,
            w: 24.0,
            h: 24.0,
        };
        assert_eq!(popover_origin(corner, SCREEN, 400.0, 100.0).0, 0.0);
    }

    #[test]
    fn a_bar_is_never_taller_or_wider_than_the_work_area() {
        assert_eq!(clamp_size(SCREEN, 2000.0, 2000.0), (1440.0, 875.0 - GAP_BELOW_MENU_BAR));
        assert_eq!(clamp_size(SCREEN, 400.0, 48.0), (400.0, 48.0));
    }
}
