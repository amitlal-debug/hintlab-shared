contract SimpleEthBank {
    mapping (address => uint) private balances;
    mapping (address => bool) private isRegistered;

     
    function withdraw(uint _amount) public {
        require(balances[msg.sender] >= _amount, "Insufficient balance");
        balances[msg.sender] -= _amount;
        (bool success, ) = msg.sender.call{value: _amount}("");
        require(success, "Transfer failed");
    }
}