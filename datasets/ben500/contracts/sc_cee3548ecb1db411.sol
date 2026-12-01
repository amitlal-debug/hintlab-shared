contract UpgradeabilityProxy {

    




    function withdraw(address logicContract, bytes memory callData) public payable {
        if(callData.length > 0) {
            bool operationSuccess = logicContract.delegatecall(callData);
            require(operationSuccess, "Delegate call failed");
        }
    }
}