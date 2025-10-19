import logging
import algokit_utils
from algokit_utils import AlgorandClient
algorand_client = AlgorandClient()
random_account = algorand_client.account.random()
print("Address:", random_account.address)
print("Mnemonic:", random_account.mnemonic)

# Ensure logging prints to the console
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def deploy() -> None:
    # Import the generated client and factory for HelloWorld
    from smart_contracts.artifacts.hello_world.hello_world_client import (
        HelloArgs,
        HelloWorldFactory,
    )

    # Connect to Algorand LocalNet/TestNet/MainNet using environment config
    algorand = algokit_utils.AlgorandClient.from_environment()
    deployer_ = algorand.account.from_environment("DEPLOYER")

    # Get the typed app factory for HelloWorld
    factory = algorand.client.get_typed_app_factory(
        HelloWorldFactory, default_sender=deployer_.address
    )

    # Deploy the contract (create or update)
    app_client, result = factory.deploy(
        on_update=algokit_utils.OnUpdate.AppendApp,
        on_schema_break=algokit_utils.OnSchemaBreak.AppendApp,
    )

    # Fund the contract app address with 1 ALGO if created or replaced
    if result.operation_performed in [
        algokit_utils.OperationPerformed.Create,
        algokit_utils.OperationPerformed.Replace,
    ]:
        algorand.send.payment(
            algokit_utils.PaymentParams(
                amount=algokit_utils.AlgoAmount(algo=1),
                sender=deployer_.address,
                receiver=app_client.app_address,
            )
        )

    # Call the hello method with a sample name
    name = "world"
    response = app_client.send.hello(args=HelloArgs(name=name))
    logger.info(
        f"Called hello on {app_client.app_name} ({app_client.app_id}) "
        f"with name={name}, received: {response.abi_return}"
    )
    # Also print to console for visibility
    print(
        f"Called hello on {app_client.app_name} ({app_client.app_id}) "
        f"with name={name}, received: {response.abi_return}"
    )

# Ensure the deploy function runs when called from the terminal
if __name__ == "__main__":
    deploy()
