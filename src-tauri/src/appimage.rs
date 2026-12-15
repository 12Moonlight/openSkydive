//! An AppImage's launcher points library, Python and GTK module paths into its own mount. Programs of
//! the host system that the app starts, such as the system Python that drives AT-SPI, must not load from there.

use std::process::Command;

/// How to rewrite `vars` without any entry under `appdir`: a new value, or `None` to unset it.
pub fn without_appdir(appdir: &str, vars: impl IntoIterator<Item = (String, String)>) -> Vec<(String, Option<String>)> {
    let root = appdir.trim_end_matches('/');
    let inside = |entry: &str| entry == root || entry.strip_prefix(root).is_some_and(|rest| rest.starts_with('/'));
    vars.into_iter()
        .filter(|(_, value)| value.split(':').any(inside))
        .map(|(name, value)| {
            let kept: Vec<&str> = value
                .split(':')
                .filter(|entry| !entry.is_empty() && !inside(entry))
                .collect();
            (name, (!kept.is_empty()).then(|| kept.join(":")))
        })
        .collect()
}

/// Gives `command` the host's own environment when this app runs from an AppImage.
pub fn use_host_environment(command: &mut Command) {
    let (Some(_), Ok(appdir)) = (std::env::var_os("APPIMAGE"), std::env::var("APPDIR")) else {
        return;
    };
    let vars =
        std::env::vars_os().filter_map(|(name, value)| Some((name.into_string().ok()?, value.into_string().ok()?)));
    for (name, value) in without_appdir(&appdir, vars) {
        match value {
            Some(value) => command.env(name, value),
            None => command.env_remove(name),
        };
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    const APPDIR: &str = "/tmp/.mount_openSkAbc123";

    fn rewrite(vars: &[(&str, &str)]) -> Vec<(String, Option<String>)> {
        without_appdir(APPDIR, vars.iter().map(|(n, v)| (n.to_string(), v.to_string())))
    }

    #[test]
    fn a_variable_that_only_points_into_the_appimage_is_unset() {
        let changes = rewrite(&[
            ("PYTHONHOME", "/tmp/.mount_openSkAbc123/usr/"),
            ("GI_TYPELIB_PATH", "/tmp/.mount_openSkAbc123//usr/lib/girepository-1.0"),
            (
                "LD_LIBRARY_PATH",
                "/tmp/.mount_openSkAbc123/usr/lib/:/tmp/.mount_openSkAbc123/usr/lib32/:",
            ),
        ]);
        assert_eq!(
            changes,
            [
                ("PYTHONHOME".to_string(), None),
                ("GI_TYPELIB_PATH".to_string(), None),
                ("LD_LIBRARY_PATH".to_string(), None),
            ]
        );
    }

    #[test]
    fn the_host_entries_of_a_path_list_are_kept_in_order() {
        let changes = rewrite(&[(
            "XDG_DATA_DIRS",
            "/tmp/.mount_openSkAbc123/usr/share:/usr/share:/usr/local/share",
        )]);
        assert_eq!(
            changes,
            [(
                "XDG_DATA_DIRS".to_string(),
                Some("/usr/share:/usr/local/share".to_string())
            )]
        );
    }

    #[test]
    fn variables_without_an_appimage_entry_are_left_alone() {
        let changes = rewrite(&[
            ("HOME", "/home/kai"),
            ("PATH", "/usr/bin:/bin"),
            ("DISPLAY", ":0"),
            ("OTHER", "/tmp/.mount_openSkAbc123-not-ours/lib"),
        ]);
        assert_eq!(changes, []);
    }

    #[test]
    fn an_empty_entry_left_by_the_launcher_is_dropped_so_it_cannot_mean_the_working_directory() {
        let changes = rewrite(&[("PATH", "/tmp/.mount_openSkAbc123/usr/bin/::/usr/bin")]);
        assert_eq!(changes, [("PATH".to_string(), Some("/usr/bin".to_string()))]);
    }
}
