# Comment Information

Below part of my nvim todo configuration, recently I added the `desc = ...` fields, without any usage in the plugin, just to explain what they are intended for.

Highest priority have `IDEA`,`NEXT`,`WARN`, and `ERROR`.

`TASK` is usually important but not urgent, usually more like a strategic marking over different locations.

`TODO` are the next implementation step, usually split into executable pieces where `LATER` is similar but not urgent at all.

Depending on the prompt, the `TASK` can be more important or the `TODO`, usually specified before.

The `AI` mark are usually placed for the current prompt and signalize clearly where direct action, intervention or important information is located.

```lua
{
            IDEA = {
                icon = " ", -- IDEA:
                color = "idea",
                alt = { "STRATEGY", "INSPIRATION", "IDEAS" },
                desc = "Future Ideas - Ready for future Exploration or Implementation",
            },
            NEXT = {
                icon = "󰓥 ", -- NEXT:
                color = "next",
                alt = { "IMPORTANT" },
                desc = "Urgent or Important tasks - Resolve Soon or when Possible (waiting until other componets ready)",
            },
            TASK = {
                icon = "", -- TASK:
                color = "task",
                alt = { "COLLECT", "EXTRACT" },
                desc = "Multi-level usually heavyier, affects multiple locations of files",
            },
            TODO = {
                icon = " ", -- TODO:
                color = "todo",
                alt = { "MOVE", "REMOVE", "REFACTOR", "MERGE", "RENAME" },
                desc = "Just do it. Now, later, latest before publish",
            },
            AI = {
                icon = "󰚩 ", -- AI:
                color = "ai",
                alt = { "AI_TASK", "AI_QUESTION", "AI_IGNORE", "AI_FOCUS" },
                desc = "Direct Attention - Guide the prompts",
            },
            NOTE = {
                icon = " ", -- NOTE:
                color = "note",
                alt = { "INFO", "LATER" },
                desc = "Useful hints for future inspection or modification",
            },
            PARAM = {
                icon = "󰵚", -- PARAM:
                color = "param",
                alt = { "ENTRY", "HERE" },
                desc = "Precisily mark values that might need configuration",
            },
            TEST = {
                icon = "⏲ ", -- TEST:
                color = "test",
                alt = { "TESTING", "PASSED", "FAILED" },
                desc = "Hint experiments or show where a test is not already confirmed",
            },
            WARN = {
                icon = " ", --WARN:
                color = "warn",
                alt = { "WARNING", "HACK", "FAIL" },
                desc = "Clear and strong mark where might be danger",
            },
            ERROR = {
                icon = "󰛕 ", -- ERROR:
                color = "error",
                alt = { "FIXME", "BUG", "FIXIT", "ISSUE", "FIX" },
                desc = "Mark what is already broken, doomed or needs consideration soon",
            },
        }
```
