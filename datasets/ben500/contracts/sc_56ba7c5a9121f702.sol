contract CHCommittee {

    function executeCall(
        address targetAddress,
        uint256 amount,
        uint256 gasLimit,
        bytes memory data
    ) external payable returns (bool success) {
         
        return targetAddress.call.value(amount).gas(gasLimit)(data);
    }
}