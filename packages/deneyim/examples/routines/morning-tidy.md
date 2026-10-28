# Example routine · Morning tidy (every day, after the Radar scan; 20-30 minutes of agent time)
> TR: Örnek rutin "sabah düzeni". Ellipix › Kontrol › Rutinler'de açılır; saati ve kapsamı sen seçersin.

Prompt for the agent:
1. `session_info`, `inbox_list`: answer or acknowledge the person's messages (`inbox_ack`); decisions stay with the person.
2. `radar_search` for today's strongest finds that match the person card; write the 3 most useful in one line each as a note, ask which to keep.
3. `next_action`: list today's 3 most important items; anything stuck for 2+ days gets one line "why stuck + one next step".
4. Approved tidy-up suggestions only (nothing without a tick); nothing is deleted, only archived.
5. One short note "what I did this morning" with evidence links. Done.
