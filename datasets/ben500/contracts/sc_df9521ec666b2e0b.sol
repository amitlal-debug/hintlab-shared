contract LuckyETH {

     
    mapping(address => uint256) private pendingWithdrawals;

     
    function playerWithdrawPendingTransactions() public returns (bool) {
        uint256 amountToWithdraw = pendingWithdrawals[msg.sender];

         
        if (msg.sender.send(amountToWithdraw)) {
            pendingWithdrawals[msg.sender] = 0;
            return true;
        } else {
             
            pendingWithdrawals[msg.sender] = amountToWithdraw;
            return false;
        }
    }
}