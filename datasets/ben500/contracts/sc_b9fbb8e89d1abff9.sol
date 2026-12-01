contract AddressProxy {

    






    function execCustom(
        address targetAddress,
        bytes memory callData,
        uint256 callValue,
        uint256 gasLimit
    ) payable external {
        require(targetAddress.call{value: callValue, gas: gasLimit}(callData));
    }
}