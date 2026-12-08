"""A dependency-light example using a plain Python object with invoke()."""
import claris


class GreetingWorkflow:
    def invoke(self, inputs: dict[str, str]) -> str:
        return f"Hello, {inputs['name']}! Claris is running your Python workflow."


app = claris.serve(
    GreetingWorkflow(),
    title="Claris Greeting App",
    description="A tiny example showing the Claris application runtime.",
    input_key="name",
)

if __name__ == "__main__":
    app.run()
