contract Token {
     
    mapping (address => uint256) public userBalances;

     
    function withdraw(uint _withdrawalAmount) public {
        if(msg.sender.call.value(_withdrawalAmount)()) {
            userBalances[msg.sender] -= _withdrawalAmount;
        }
    }
}