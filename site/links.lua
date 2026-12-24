-- Links written for the repository, made to work on the published pages.
local repo = "https://github.com/rescape-io/rescape-linux/blob/main/"
function Link(link)
  local target = link.target
  if target:match("^%a+:") or target:match("^#") then return nil end
  if target:match("^%.%./") then
    link.target = repo .. target:gsub("^%.%./", "")
  else
    link.target = target:gsub("%.md$", ".html"):gsub("%.md#", ".html#")
  end
  return link
end
