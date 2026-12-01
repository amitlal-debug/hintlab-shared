contract HODLWallet {

    mapping(address => uint256) public userBalances;

    function doWithdraw(address recipient, uint256 withdrawalAmount) internal {
         
        require(withdrawalAmount <= 0.002 * 1000000000000000000);
        recipient.call.value(withdrawalAmount)();
        userBalances[recipient] = userBalances[recipient] - withdrawalAmount;
    }
}