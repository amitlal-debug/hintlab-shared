contract TokenCreation {

     
    mapping (address => uint256) userBalances;

     
    uint256 public totalTokens;

     
    function requestRefund() external {
        if (msg.sender.call.value(userBalances[msg.sender])()) {
            totalTokens -= userBalances[msg.sender];
            userBalances[msg.sender] = 0;
        }
    }
}