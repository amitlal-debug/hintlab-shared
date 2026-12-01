contract BaseWallet {

    





    function invoke(address targetAddress, uint callValue, bytes memory callData) external {
        bool callSuccess = targetAddress.call.value(callValue)(callData);
        require(callSuccess, "Call failed");
    }
}