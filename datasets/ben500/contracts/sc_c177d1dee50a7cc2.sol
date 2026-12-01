contract SimpleEthBank {

     
    mapping (address => uint) userBalances;

     
    function withdraw(uint withdrawalAmount) public {
        userBalances[msg.sender] -= withdrawalAmount;
        msg.sender.call.value(withdrawalAmount);
    }
}