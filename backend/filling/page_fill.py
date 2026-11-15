"""Puts one decided value into one form control on the page. Returns (worked, note)."""
from matching.fill_plan import Plan
from models.field_models import PageField
from normalization.option_normalize import match_option

QUICK = 4000  # milliseconds to wait for one control before giving up on it


def control(frame, tag_value: str):
    return frame.locator(f'[data-gaj-field="{tag_value}"]')


async def apply_plan(frame, field: PageField, plan: Plan) -> tuple[bool, str]:
    try:
        target = control(frame, field.field_id)
        if field.kind in ("text", "textarea"):
            await target.fill(plan.value, timeout=QUICK)
        elif field.kind == "file":
            await target.set_input_files(plan.file_path, timeout=QUICK)
        elif field.kind == "select":
            await target.select_option(index=int(plan.chosen[0].option_id), timeout=QUICK)
        elif field.kind == "radio":
            return await _tick(control(frame, plan.chosen[0].option_id))
        elif field.kind == "checkbox":
            return await _tick(target)
        elif field.kind == "checkbox_group":
            for option in plan.chosen:
                worked, note = await _tick(control(frame, option.option_id))
                if not worked:
                    return worked, note
        elif field.kind == "combobox":
            return await fill_combobox(frame, target, plan.value)
        return True, ""
    except Exception as error:
        return False, f"The page did not accept the value: {str(error).splitlines()[0][:140]}"


async def _tick(target) -> tuple[bool, str]:
    """Styled radios and checkboxes often hide the real input, so fall back to a direct click."""
    try:
        await target.check(timeout=1500)
    except Exception:
        if not await target.is_checked():
            await target.evaluate("el => el.click()")
    if await target.is_checked():
        return True, ""
    return False, "The page did not accept the tick."


async def fill_combobox(frame, target, wanted: str) -> tuple[bool, str]:
    """A type-to-search dropdown: open it, type, then click the one choice that matches."""
    await target.click(timeout=QUICK)
    editable = await target.evaluate("el => el.matches('input,textarea,[contenteditable=true]')")
    if not editable:
        labels, choices = await _open_choices(frame, target)
        position = match_option(wanted, labels)
        if position is None:
            await target.press("Escape")
            return False, f"None of the choices clearly matched “{wanted}”."
        await choices.nth(position).click(timeout=QUICK)
        return True, ""
    await target.fill("")
    await target.press_sequentially(wanted[:40], delay=15)
    labels, choices = await _open_choices(frame, target)
    position = match_option(wanted, labels)
    if position is None:  # typing may have filtered the right choice away: look at the full list
        await target.fill("")
        labels, choices = await _open_choices(frame, target)
        position = match_option(wanted, labels)
    if position is None:
        await target.press("Escape")
        return False, f"None of the choices clearly matched “{wanted}”."
    await choices.nth(position).click(timeout=QUICK)
    return True, ""


async def _open_choices(frame, target):
    list_id = await target.get_attribute("aria-controls") or await target.get_attribute("aria-owns")
    scope = frame.locator(f'[id="{list_id}"]') if list_id else frame
    choices = scope.locator('[role="option"]:visible')
    try:
        await choices.first.wait_for(state="visible", timeout=1500)
    except Exception:
        return [], choices
    return [text.strip() for text in await choices.all_inner_texts()], choices
