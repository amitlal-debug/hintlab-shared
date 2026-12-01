contract LuckyETH {

     
    mapping(address => uint) public pendingWithdrawals;

     
    function withdrawPlayerFunds() public returns (bool success) {
        uint amountToWithdraw = pendingWithdrawals[msg.sender];
        pendingWithdrawals[msg.sender] = 0;

         
        if (msg.sender.send(amountToWithdraw)) {
            return true;
        } else {
             
            pendingWithdrawals[msg.sender] = amountToWithdraw;
            return false;
        }
    }
}