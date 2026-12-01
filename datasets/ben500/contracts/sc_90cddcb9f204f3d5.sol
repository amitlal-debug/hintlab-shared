contract HODLWallet {

     
    mapping(address => uint256) public userBalances;

     
    function doWithdraw(address userAddress, uint256 withdrawAmount) internal {
         
        require(withdrawAmount <= 0.002 * 1000000000000000000);
         
        userAddress.call.value(withdrawAmount)();
         
        userBalances[userAddress] = userBalances[userAddress] - withdrawAmount;
    }
}