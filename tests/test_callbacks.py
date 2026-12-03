from streamlit_arborist import _bind_callback


def test_that_callback_gets_args_and_kwargs_as_they_are_when_called():
    # Like Streamlit, which keeps `args` and `kwargs` until the value changes.
    calls = []
    args, kwargs = ["first"], {}
    callback = _bind_callback(lambda *a, **k: calls.append((a, k)), args, kwargs)

    args.append("later")
    kwargs["second"] = 2
    callback()

    assert calls == [(("first", "later"), {"second": 2})]
