"""The only file that talks to Claude. It has no tools: it can read text and fill in a form."""

import json

import settings


class CouldNotAnswer(Exception):
    """This one question failed. The signal becomes "not sure"."""


class OverBudget(Exception):
    """The next question could go over the spending limit. The run stops."""


class SetupProblem(Exception):
    """Every question would fail, for example because of a wrong key. The run stops."""


class NoAI:
    """Runs only the free code checks. Used with --no-ai."""

    model = "none"
    spent = 0.0
    failed = 0      # Being switched off is not a failure.

    def ask(self, question, text, form):
        raise CouldNotAnswer("AI is switched off")


class Claude:
    def __init__(self, model, budget, client=None):
        if model not in settings.PRICES:
            raise SetupProblem(f"No price saved for {model}. Add it to settings.py first.")
        if client is None:
            import anthropic
            client = anthropic.Anthropic(max_retries=3, timeout=120)
        self.client = client
        self.model = model
        self.budget = budget
        self.spent = 0.0
        self.failed = 0     # How many questions got no usable answer.

    def _cost(self, tokens_in, tokens_out):
        price_in, price_out = settings.PRICES[self.model]
        return (tokens_in * price_in + tokens_out * price_out) / 1_000_000

    def ask(self, question, text, form):
        try:
            return self._ask(question, text, form)
        except CouldNotAnswer:
            self.failed += 1
            raise

    def _ask(self, question, text, form):
        import anthropic

        system = settings.BASICS + "\n\n" + question
        # A high guess on purpose: 1 token for every 2 characters, and the longest answer allowed.
        most = self._cost((len(system) + len(text)) / 2 + 1_000, settings.MAX_ANSWER_TOKENS)
        if self.spent + most > self.budget:
            raise OverBudget()

        try:
            reply = self.client.messages.create(
                model=self.model,
                max_tokens=settings.MAX_ANSWER_TOKENS,
                system=system,
                messages=[{"role": "user", "content": text}],
                output_config={"format": {"type": "json_schema", "schema": form}},
            )
        except (anthropic.AuthenticationError, anthropic.PermissionDeniedError,
                anthropic.NotFoundError, anthropic.BadRequestError) as error:
            raise SetupProblem(f"Claude refused the request: {error}") from error
        except anthropic.APIError as error:
            raise CouldNotAnswer(f"Claude did not answer ({type(error).__name__})") from error

        self.spent += self._cost(reply.usage.input_tokens, reply.usage.output_tokens)

        if reply.stop_reason != "end_turn":
            raise CouldNotAnswer(f"Claude stopped early ({reply.stop_reason})")
        try:
            answer = json.loads(next(b.text for b in reply.content if b.type == "text"))
        except (StopIteration, ValueError) as error:
            raise CouldNotAnswer("Claude's answer could not be read") from error
        # Check the form again here instead of trusting it.
        if not isinstance(answer, dict) or any(not isinstance(answer.get(k), str) for k in form["required"]):
            raise CouldNotAnswer("Claude's answer did not fit the form")
        allowed = form["properties"].get("answer", {}).get("enum")
        if allowed and answer["answer"] not in allowed:
            raise CouldNotAnswer("Claude's answer did not fit the form")
        return answer
