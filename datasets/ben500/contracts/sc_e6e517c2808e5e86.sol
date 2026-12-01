contract SimpleDAO {

     
    mapping (address => uint) public userBalances;

     
    function withdraw(uint withdrawalAmount) {
        msg.sender.call.value(withdrawalAmount)();
        userBalances[msg.sender] -= withdrawalAmount;
    }
}