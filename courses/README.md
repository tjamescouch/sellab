# Courses

Graduate-level laboratory courses built around [sel](https://github.com/tjamescouch/sel) and its companion tools. Each course is a directory of numbered lab folders containing an instructor guide, reproducible drivers with pinned outputs, and ready-to-distribute handouts.

| Course | Focus | Labs |
|---|---|---:|
| [Fixed-Point Hardware with SEL](fixed-point-hardware/README.md) | Fixed-point word formats, refusals, stalling, and RTL compilation with `sel2rtl` | 1 |

## Layout

```text
courses/
  <course-slug>/
    README.md              # course overview and lab table
    lab00-<topic>/
      README.md            # instructor guide, schedule, exercises, grading
      <driver>.py          # reproducible script with pinned results
      handouts/            # source and report files ready for class
```
