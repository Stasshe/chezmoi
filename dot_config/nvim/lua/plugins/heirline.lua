return {
  "rebelot/heirline.nvim",
  opts = function(_, opts)
    local status = require "astroui.status"

    opts.winbar = nil
    opts.statusline = {
      hl = { fg = "fg", bg = "bg" },
      status.component.mode(),
      status.component.git_branch(),
      status.component.file_info(),
      status.component.git_diff(),
      status.component.diagnostics(),
      status.component.fill(),
      status.component.lsp(),
      status.component.virtual_env(),
      status.component.treesitter(),
      {
        condition = function()
          return vim.bo.buftype == "" and (vim.bo.filetype == "markdown" or vim.bo.filetype == "text")
        end,
        provider = function()
          local tick = vim.b.changedtick
          local count = vim.b.statusline_char_count
          if not count or count.tick ~= tick then
            local lines = vim.api.nvim_buf_get_lines(0, 0, -1, false)
            count = { tick = tick, chars = vim.str_utfindex(table.concat(lines), "utf-32") }
            vim.b.statusline_char_count = count
          end
          return (" %d chars "):format(count.chars)
        end,
      },
      status.component.cmd_info {
        surround = {
          separator = "right",
          color = "cmd_info_bg",
          condition = function()
            local condition = require "astroui.status.condition"
            return condition.is_hlsearch() or condition.is_macro_recording() or condition.is_statusline_showcmd()
          end,
        },
      },
      status.component.nav(),
      status.component.mode { surround = { separator = "right" } },
    }
  end,
}
