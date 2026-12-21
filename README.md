# msav

missav m3u8 video downloader

## usage

install external apps:
- aria2c
- ffmpeg

write a toml file such as `av.toml` with text:

```toml
save_path = 'av' # default '.'
[[av]]
code = 'LULU-234'
desc = ''
m3u8_url = 'https://...'
# ignore = false
[[av]]
code = '...'
m3u8_url = '...'
```

run `uv run msav av.toml`

next run will continue not completed task.
